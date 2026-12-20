// Runs inside the app on a simulated iPad. A pretend grid plays back what a
// real one sent (grid.json), first to the app over Core MIDI, then to the plugin.
#import <XCTest/XCTest.h>
#import <CoreMIDI/CoreMIDI.h>
#import <AVFoundation/AVFoundation.h>
#import <CoreAudioKit/CoreAudioKit.h>
#import <WebKit/WebKit.h>

@interface PetriTests : XCTestCase
@end
@implementation PetriTests {
    MIDIClientRef _client;
}
- (void)rest:(double)s { [NSRunLoop.mainRunLoop runUntilDate:[NSDate dateWithTimeIntervalSinceNow:s]]; }
- (BOOL)until:(double)s :(BOOL (^)(void))ok {
    for (double t = 0; t < s; t += .1) { if (ok()) return YES; [self rest:.1]; }
    return ok();
}
// for the pictures: the build script takes one when it sees this line
- (void)picture:(NSString *)name { fprintf(stderr, "PICTURE %s\n", name.UTF8String); NSLog(@"PICTURE %@", name); [self rest:6]; }
- (NSArray *)recorded {
    return [NSJSONSerialization JSONObjectWithData:[NSData dataWithContentsOfURL:[[NSBundle bundleForClass:self.class] URLForResource:@"grid" withExtension:@"json"]] options:0 error:nil];
}
- (UIWindow *)window { return [(id)UIApplication.sharedApplication.delegate window]; }
- (WKWebView *)webIn:(UIView *)v {
    if ([v isKindOfClass:WKWebView.class]) return (id)v;
    for (UIView *s in v.subviews) { WKWebView *w = [self webIn:s]; if (w) return w; }
    return nil;
}
- (NSString *)ask:(WKWebView *)w :(NSString *)js {
    __block NSString *r = nil; __block BOOL done = NO;
    [w evaluateJavaScript:js completionHandler:^(id v, NSError *e) { r = e ? [@"error " stringByAppendingString:e.description] : [NSString stringWithFormat:@"%@", v]; done = YES; }];
    [self until:5 :^{ return done; }];
    return r;
}

- (void)test1_App {
    WKWebView *web = [self webIn:self.window.rootViewController.view];
    XCTAssertNotNil(web);
    BOOL up = [self until:60 :^{ return [[self ask:web :@"document.getElementById('heard').textContent"] isEqual:@"No grid picked yet."]; }];
    XCTAssertTrue(up, @"Petri starts: %@", [self ask:web :@"document.getElementById('heard').textContent"]);
    [self picture:@"1 no grid"];

    // plug in the pretend grid
    MIDIClientCreateWithBlock(CFSTR("test"), &_client, ^(const MIDINotification *n) {});
    MIDIEndpointRef from, to;
    NSMutableArray *got = [NSMutableArray array];
    XCTAssertEqual(MIDISourceCreate(_client, CFSTR("iii"), &from), noErr);
    MIDIDestinationCreateWithBlock(_client, CFSTR("iii"), &to, ^(const MIDIPacketList *l, void *r) {
        NSData *d = [NSData dataWithBytes:l->packet[0].data length:l->packet[0].length];
        @synchronized (got) { [got addObject:d]; }
    });
    BOOL found = [self until:10 :^{ return [[self ask:web :@"document.getElementById('port').value"] isEqual:@"iii"]; }];
    XCTAssertTrue(found, @"finds the grid: %@", [self ask:web :@"document.getElementById('port').innerText"]);
    BOOL talks = [self until:10 :^BOOL { @synchronized (got) { return got.count > 0; } }];
    XCTAssertTrue(talks, @"says hello to the grid");
    for (NSArray *m in self.recorded) {
        Byte d[3] = {[m[1] intValue], [m[2] intValue], [m[3] intValue]};
        MIDIPacketList l; MIDIPacket *p = MIDIPacketListInit(&l);
        MIDIPacketListAdd(&l, sizeof l, p, 0, 3, d);
        MIDIReceived(from, &l);
        [self rest:.01];
    }
    BOOL heard = [self until:5 :^{ return [[self ask:web :@"document.getElementById('heard').textContent"] isEqual:@"Hearing iii."]; }];
    XCTAssertTrue(heard, @"hears the grid");
    [self rest:2];
    NSString *red = [self ask:web :@"(()=>{const d=document.getElementById('screen').getContext('2d').getImageData(0,0,1024,600).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i]>200&&d[i+1]<80&&d[i+2]<80)n++;return n})()"];
    XCTAssertGreaterThan(red.intValue, 5000, @"shows track 1");
    [self picture:@"2 grid"];
    MIDIEndpointDispose(from); MIDIEndpointDispose(to);
    XCTAssertTrue(([self until:10 :^{ return [[self ask:web :@"document.getElementById('port').value"] isEqual:@""]; }]), @"notices the unplugged grid");
}

- (void)test2_Plugin {
    AudioComponentDescription d = {'aumi', 'Ptri', 'Goos', 0, 0};
    __block AVAudioUnit *unit = nil; __block NSError *bad = nil; __block BOOL done = NO;
    [self until:20 :^BOOL { return [AVAudioUnitComponentManager.sharedAudioUnitComponentManager componentsMatchingDescription:d].count > 0; }];
    XCTAssertEqual([AVAudioUnitComponentManager.sharedAudioUnitComponentManager componentsMatchingDescription:d].count, 1, @"iPadOS lists the plugin");
    [AVAudioUnit instantiateWithComponentDescription:d options:0 completionHandler:^(AVAudioUnit *u, NSError *e) { unit = u; bad = e; done = YES; }];
    [self until:30 :^{ return done; }];
    XCTAssertNotNil(unit, @"opens: %@", bad);
    if (!unit) return;
    AUAudioUnit *au = unit.AUAudioUnit;
    XCTAssertEqualObjects(au.MIDIOutputNames, (@[@"Notes", @"Grid"]));
    NSMutableArray *notes = [NSMutableArray array], *grid = [NSMutableArray array];
    au.MIDIOutputEventBlock = ^OSStatus(AUEventSampleTime t, uint8_t cable, NSInteger n, const uint8_t *b) {
        NSData *m = [NSData dataWithBytes:b length:n];
        @synchronized (notes) { [cable ? grid : notes addObject:m]; }
        return noErr;
    };
    NSError *e = nil;
    AVAudioFormat *f = [[AVAudioFormat alloc] initStandardFormatWithSampleRate:48000 channels:2];
    [au.outputBusses[0] setFormat:f error:&e];
    XCTAssertTrue([au allocateRenderResourcesAndReturnError:&e], @"%@", e);

    // its screen
    __block UIViewController *vc = nil; done = NO;
    [au requestViewControllerWithCompletionHandler:^(UIViewController *v) { dispatch_async(dispatch_get_main_queue(), ^{ vc = v; done = YES; }); }];
    [self until:20 :^{ return done; }];
    XCTAssertNotNil(vc, @"has a screen");
    UIViewController *root = self.window.rootViewController;
    if (vc) { [root addChildViewController:vc]; vc.view.frame = CGRectInset(root.view.bounds, 60, 120); [root.view addSubview:vc.view]; [vc didMoveToParentViewController:root]; }

    // a host's audio thread
    AURenderBlock render = au.renderBlock;
    AUScheduleMIDIEventBlock play = au.scheduleMIDIEventBlock;
    XCTAssertNotNil(play);
    __block BOOL stop = NO;
    AVAudioPCMBuffer *buf = [[AVAudioPCMBuffer alloc] initWithPCMFormat:f frameCapacity:512];
    buf.frameLength = 512;
    NSThread *t = [[NSThread alloc] initWithBlock:^{
        AudioTimeStamp ts = {.mSampleTime = 0, .mFlags = kAudioTimeStampSampleTimeValid};
        while (!stop) {
            AudioUnitRenderActionFlags fl = 0;
            render(&fl, &ts, 512, 0, buf.mutableAudioBufferList, nil);
            ts.mSampleTime += 512;
            usleep(10600);
        }
    }];
    [t start];
    BOOL hello = [self until:60 :^BOOL { @synchronized (notes) { return grid.count > 0; } }];
    XCTAssertTrue(hello, @"the plugin's screen talks to the grid");
    [self picture:@"3 plugin waiting"];
    for (NSArray *m in self.recorded) {
        uint8_t b[3] = {[m[1] intValue], [m[2] intValue], [m[3] intValue]};
        play(AUEventSampleTimeImmediate, 0, 3, b);
        [self rest:.01];
    }
    uint8_t on[3] = {0x91, 60, 100}, off[3] = {0x81, 60, 0};
    play(AUEventSampleTimeImmediate, 0, 3, on); [self rest:.1]; play(AUEventSampleTimeImmediate, 0, 3, off);
    [self rest:1];
    @synchronized (notes) {
        XCTAssertEqualObjects(notes, (@[[NSData dataWithBytes:on length:3], [NSData dataWithBytes:off length:3]]), @"notes go through, and only notes");
    }
    [self picture:@"4 plugin"];
    stop = YES; [self rest:.2];
    [vc.view removeFromSuperview];
    [au deallocateRenderResources];
}
@end
