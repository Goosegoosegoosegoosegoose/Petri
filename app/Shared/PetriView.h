// PetriView: Petri's screen (web/ipad.html, from inside the app) and its MIDI.
#import <UIKit/UIKit.h>
#import <WebKit/WebKit.h>

@interface PetriView : UIView
// plugin = YES: the host (AUM) does the wiring, so there's no list of ports
- (instancetype)initAsPlugin:(BOOL)plugin;
// the ports that can be picked, as @{@"id":…, @"name":…, @"in":@YES, @"out":@YES}
- (void)setPorts:(NSArray<NSDictionary *> *)ports;
// a message from the port. Any thread.
- (void)receive:(uint8_t)a :(uint8_t)b :(uint8_t)c from:(NSString *)port;
// ask the grid for everything again (after being hidden)
- (void)again;
// the page sends a message. Main thread.
@property (nonatomic, copy) void (^send)(NSString *port, uint8_t a, uint8_t b, uint8_t c);
@property (nonatomic, readonly) WKWebView *web;
@end
