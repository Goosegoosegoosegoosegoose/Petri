// The Petri app: the screen, and every MIDI device plugged into the iPad.
#import <UIKit/UIKit.h>
#import <CoreMIDI/CoreMIDI.h>
#import "PetriView.h"

@interface PetriController : UIViewController
@property (nonatomic) PetriView *petri;
@end
@implementation PetriController {
    MIDIClientRef _client;
    MIDIPortRef _in, _out;
    NSMutableDictionary<NSString *, NSNumber *> *_sources, *_targets;   // port name -> endpoint
    NSMutableSet<NSNumber *> *_joined;
    NSMutableDictionary<NSNumber *, NSString *> *_names;                // kept: CoreMIDI holds on to them
}
- (BOOL)prefersStatusBarHidden { return YES; }
- (BOOL)prefersHomeIndicatorAutoHidden { return YES; }
- (UIRectEdge)preferredScreenEdgesDeferringSystemGestures { return UIRectEdgeAll; }

static NSString *nameOf(MIDIEndpointRef e) {
    CFStringRef s = NULL;
    MIDIObjectGetStringProperty(e, kMIDIPropertyDisplayName, &s);
    return s ? CFBridgingRelease(s) : @"MIDI";
}

- (void)viewDidLoad {
    [super viewDidLoad];
    self.view.backgroundColor = UIColor.blackColor;
    _joined = [NSMutableSet set];
    _names = [NSMutableDictionary dictionary];
    _petri = [[PetriView alloc] initAsPlugin:NO];
    _petri.frame = self.view.bounds;
    _petri.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleHeight;
    [self.view addSubview:_petri];

    __weak typeof(self) me = self;
    MIDIClientCreateWithBlock(CFSTR("Petri"), &_client, ^(const MIDINotification *n) {
        if (n->messageID == kMIDIMsgSetupChanged) dispatch_async(dispatch_get_main_queue(), ^{ [me look]; });
    });
    PetriView *view = _petri;
    MIDIInputPortCreateWithProtocol(_client, CFSTR("in"), kMIDIProtocol_1_0, &_in, ^(const MIDIEventList *list, void *ref) {
        NSString *name = (__bridge NSString *)ref;
        const MIDIEventPacket *p = &list->packet[0];
        for (UInt32 i = 0; i < list->numPackets; i++) {
            for (UInt32 k = 0; k < p->wordCount;) {
                UInt32 w = p->words[k], kind = w >> 28;
                if (kind == 2) [view receive:w >> 16 & 255 :w >> 8 & 127 :w & 127 from:name];
                k += kind < 3 || kind == 6 || kind == 7 ? 1 : kind < 5 || (kind >= 8 && kind <= 10) ? 2 : kind == 11 || kind == 12 ? 3 : 4;
            }
            p = MIDIEventPacketNext(p);
        }
    });
    MIDIOutputPortCreate(_client, CFSTR("out"), &_out);
    _petri.send = ^(NSString *port, uint8_t a, uint8_t b, uint8_t c) { [me send:port :a :b :c]; };
    [NSNotificationCenter.defaultCenter addObserverForName:UIApplicationWillEnterForegroundNotification object:nil queue:nil usingBlock:^(NSNotification *n) { [me look]; [me.petri again]; }];
    [self look];
}

- (void)look {
    _sources = [NSMutableDictionary dictionary];
    _targets = [NSMutableDictionary dictionary];
    NSMutableSet *here = [NSMutableSet set];
    for (ItemCount i = 0; i < MIDIGetNumberOfSources(); i++) {
        MIDIEndpointRef e = MIDIGetSource(i);
        NSString *name = nameOf(e);
        if (!_sources[name]) _sources[name] = @(e);
        [here addObject:@(e)];
        if (![_joined containsObject:@(e)]) {
            _names[@(e)] = name;
            MIDIPortConnectSource(_in, e, (__bridge void *)_names[@(e)]);
        }
    }
    _joined = here;
    for (ItemCount i = 0; i < MIDIGetNumberOfDestinations(); i++) {
        MIDIEndpointRef e = MIDIGetDestination(i);
        if (!_targets[nameOf(e)]) _targets[nameOf(e)] = @(e);
    }
    NSMutableArray *ports = [NSMutableArray array];
    for (NSString *n in [[NSSet setWithArray:[_sources.allKeys arrayByAddingObjectsFromArray:_targets.allKeys]].allObjects sortedArrayUsingSelector:@selector(localizedStandardCompare:)])
        [ports addObject:@{@"id": n, @"name": n, @"in": @(_sources[n] != nil), @"out": @(_targets[n] != nil)}];
    [_petri setPorts:ports];
}

- (void)send:(NSString *)port :(uint8_t)a :(uint8_t)b :(uint8_t)c {
    NSNumber *e = _targets[port];
    if (!e) return;
    MIDIPacketList list;
    Byte d[3] = {a, b, c};
    MIDIPacket *p = MIDIPacketListInit(&list);
    p = MIDIPacketListAdd(&list, sizeof list, p, 0, (a & 0xF0) == 0xC0 || (a & 0xF0) == 0xD0 ? 2 : 3, d);
    if (p) MIDISend(_out, e.unsignedIntValue, &list);
}
@end

@interface AppDelegate : UIResponder <UIApplicationDelegate>
@property (nonatomic) UIWindow *window;
@end
@implementation AppDelegate
- (BOOL)application:(UIApplication *)app didFinishLaunchingWithOptions:(NSDictionary *)o {
    app.idleTimerDisabled = YES;                 // the screen stays on
    self.window = [[UIWindow alloc] initWithFrame:UIScreen.mainScreen.bounds];
    self.window.rootViewController = [PetriController new];
    [self.window makeKeyAndVisible];
    return YES;
}
@end
int main(int argc, char *argv[]) { @autoreleasepool { return UIApplicationMain(argc, argv, nil, NSStringFromClass(AppDelegate.class)); } }
