// Petri as an AUv3 MIDI plugin, for AUM and other hosts.
//   in:          the grid
//   out "Notes": the grid's notes, for the synths
//   out "Grid":  what Petri's screen tells the grid. Must go back to the grid.
#import <AVFoundation/AVFoundation.h>
#import <CoreAudioKit/CoreAudioKit.h>
#import <stdatomic.h>
#import "PetriView.h"

// One thread writes, one reads, and nobody waits
#define SIZE 4096
typedef struct { uint32_t m[SIZE]; _Atomic uint32_t w, r; } Queue;
static void put(Queue *q, uint32_t m) {
    uint32_t w = atomic_load_explicit(&q->w, memory_order_relaxed);
    if (w - atomic_load_explicit(&q->r, memory_order_acquire) >= SIZE) return;
    q->m[w % SIZE] = m;
    atomic_store_explicit(&q->w, w + 1, memory_order_release);
}
static BOOL take(Queue *q, uint32_t *m) {
    uint32_t r = atomic_load_explicit(&q->r, memory_order_relaxed);
    if (r == atomic_load_explicit(&q->w, memory_order_acquire)) return NO;
    *m = q->m[r % SIZE];
    atomic_store_explicit(&q->r, r + 1, memory_order_release);
    return YES;
}
typedef struct { Queue in, out; } Queues;

@interface PetriAudioUnit : AUAudioUnit
@property (nonatomic, readonly) Queues *queues;
@end
@implementation PetriAudioUnit {
    Queues *_q;
    AUAudioUnitBusArray *_outs, *_ins;
    AUMIDIOutputEventBlock _send;
}
- (instancetype)initWithComponentDescription:(AudioComponentDescription)d options:(AudioComponentInstantiationOptions)o error:(NSError **)e {
    if (!(self = [super initWithComponentDescription:d options:o error:e])) return nil;
    _q = calloc(1, sizeof *_q);
    AVAudioFormat *f = [[AVAudioFormat alloc] initStandardFormatWithSampleRate:44100 channels:2];
    AUAudioUnitBus *bus = [[AUAudioUnitBus alloc] initWithFormat:f error:e];
    if (!bus) return nil;
    _outs = [[AUAudioUnitBusArray alloc] initWithAudioUnit:self busType:AUAudioUnitBusTypeOutput busses:@[bus]];
    _ins = [[AUAudioUnitBusArray alloc] initWithAudioUnit:self busType:AUAudioUnitBusTypeInput busses:@[]];
    self.maximumFramesToRender = 4096;
    return self;
}
- (void)dealloc { free(_q); }
- (Queues *)queues { return _q; }
- (AUAudioUnitBusArray *)outputBusses { return _outs; }
- (AUAudioUnitBusArray *)inputBusses { return _ins; }
- (NSArray<NSString *> *)MIDIOutputNames { return @[@"Notes", @"Grid"]; }
- (BOOL)allocateRenderResourcesAndReturnError:(NSError **)e {
    if (![super allocateRenderResourcesAndReturnError:e]) return NO;
    _send = self.MIDIOutputEventBlock;
    return YES;
}
- (void)deallocateRenderResources { _send = nil; [super deallocateRenderResources]; }

- (AUInternalRenderBlock)internalRenderBlock {
    Queues *q = _q;
    __unsafe_unretained PetriAudioUnit *me = self;       // the audio thread must not count references
    return ^AUAudioUnitStatus(AudioUnitRenderActionFlags *flags, const AudioTimeStamp *time, AVAudioFrameCount frames,
                              NSInteger bus, AudioBufferList *out, const AURenderEvent *events, AURenderPullInputBlock pull) {
        __unsafe_unretained AUMIDIOutputEventBlock send = me->_send;
        for (const AURenderEvent *e = events; e; e = e->head.next) {
            if (e->head.eventType != AURenderEventMIDI) continue;
            const uint8_t *d = e->MIDI.data;
            if (e->MIDI.length < 2 || d[0] < 0x80 || d[0] >= 0xF0) continue;
            uint8_t c = e->MIDI.length > 2 ? d[2] : 0;
            put(&q->in, (uint32_t)d[0] << 16 | d[1] << 8 | c);
            if (send && (d[0] & 15) < 8) send(e->MIDI.eventSampleTime, 0, e->MIDI.length, d);   // tracks 1-8
        }
        uint32_t m;
        while (take(&q->out, &m)) {
            uint8_t d[3] = {m >> 16, m >> 8, m};
            if (send) send((AUEventSampleTime)time->mSampleTime, 1, (d[0] & 0xE0) == 0xC0 ? 2 : 3, d);
        }
        for (UInt32 i = 0; i < out->mNumberBuffers; i++)
            if (out->mBuffers[i].mData) memset(out->mBuffers[i].mData, 0, out->mBuffers[i].mDataByteSize);
        *flags |= kAudioUnitRenderAction_OutputIsSilence;
        return noErr;
    };
}
@end

@interface PetriAUViewController : AUViewController <AUAudioUnitFactory>
- (void)read;
@end
// The display link keeps its target, so give it one that doesn't keep the plugin
@interface PetriBeat : NSObject
@property (weak) PetriAUViewController *to;
@end
@implementation PetriBeat
- (void)beat:(CADisplayLink *)l { if (self.to) [self.to read]; else [l invalidate]; }
@end
@implementation PetriAUViewController {
    PetriAudioUnit *_unit;
    PetriView *_petri;
    CADisplayLink *_beat;
}
- (AUAudioUnit *)createAudioUnitWithComponentDescription:(AudioComponentDescription)d error:(NSError **)e {
    PetriAudioUnit *u = [[PetriAudioUnit alloc] initWithComponentDescription:d options:0 error:e];
    dispatch_async(dispatch_get_main_queue(), ^{ self->_unit = u; [self join]; });
    return u;
}
- (void)viewDidLoad {
    [super viewDidLoad];
    self.preferredContentSize = CGSizeMake(1024, 600);
    self.view.backgroundColor = UIColor.blackColor;
    [self join];
}
- (void)join {
    if (!_unit || !self.isViewLoaded || _petri) return;
    _petri = [[PetriView alloc] initAsPlugin:YES];
    _petri.frame = self.view.bounds;
    _petri.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleHeight;
    [self.view addSubview:_petri];
    PetriAudioUnit *u = _unit;
    _petri.send = ^(NSString *port, uint8_t a, uint8_t b, uint8_t c) { put(&u.queues->out, (uint32_t)a << 16 | b << 8 | c); };
    [_petri setPorts:@[@{@"id": @"grid", @"name": @"grid", @"in": @YES, @"out": @YES}]];
    PetriBeat *b = [PetriBeat new];
    b.to = self;
    _beat = [CADisplayLink displayLinkWithTarget:b selector:@selector(beat:)];
    [_beat addToRunLoop:NSRunLoop.mainRunLoop forMode:NSRunLoopCommonModes];
}
- (void)read {
    uint32_t m;
    while (take(&_unit.queues->in, &m)) [_petri receive:m >> 16 :m >> 8 :m from:@"grid"];
}
- (void)viewDidDisappear:(BOOL)a { [super viewDidDisappear:a]; _beat.paused = YES; }
- (void)viewDidAppear:(BOOL)a {
    [super viewDidAppear:a];
    if (!_beat.paused) return;
    uint32_t m;
    while (take(&_unit.queues->in, &m)) {}      // what it missed while closed: ask the grid for everything instead
    _beat.paused = NO;
    [_petri again];
}
@end
