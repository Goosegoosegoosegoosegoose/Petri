#import "PetriView.h"
#import <os/lock.h>

// Gives the page its files, from the app itself. Nothing comes from the internet.
@interface PetriFiles : NSObject <WKURLSchemeHandler>
@end
@implementation PetriFiles
- (void)webView:(WKWebView *)web startURLSchemeTask:(id<WKURLSchemeTask>)task {
    NSURL *url = task.request.URL;
    NSString *path = [[NSBundle bundleForClass:PetriFiles.class].resourcePath stringByAppendingPathComponent:url.path];
    NSData *data = [url.path containsString:@".."] ? nil : [NSData dataWithContentsOfFile:path];
    NSString *type = @{@"html": @"text/html; charset=utf-8", @"js": @"text/javascript; charset=utf-8", @"mjs": @"text/javascript; charset=utf-8",
                       @"json": @"application/json; charset=utf-8", @"wasm": @"application/wasm"}[url.pathExtension] ?: @"application/octet-stream";
    NSHTTPURLResponse *answer = [[NSHTTPURLResponse alloc] initWithURL:url statusCode:data ? 200 : 404 HTTPVersion:@"HTTP/1.1"
        headerFields:@{@"Content-Type": type, @"Content-Length": [NSString stringWithFormat:@"%lu", (unsigned long)data.length], @"Cache-Control": @"no-store"}];
    [task didReceiveResponse:answer];
    [task didReceiveData:data ?: [NSData data]];
    [task didFinish];
}
- (void)webView:(WKWebView *)web stopURLSchemeTask:(id<WKURLSchemeTask>)task {}
@end

// The page talks to the app through this, without keeping the view alive
@interface PetriEar : NSObject <WKScriptMessageHandler>
@property (weak) PetriView *view;
@end

@interface PetriView () <WKNavigationDelegate>
- (void)heard:(id)body;
@end

@implementation PetriEar
- (void)userContentController:(WKUserContentController *)c didReceiveScriptMessage:(WKScriptMessage *)m { [self.view heard:m.body]; }
@end

// Web MIDI for the page: the same functions a browser with MIDI has
static NSString *const SHIM = @"(() => {"
"const post = m => webkit.messageHandlers.petri.postMessage(m);"
"const acc = { inputs: new Map(), outputs: new Map(), onstatechange: null, sysexEnabled: false };"
"window.petriPorts = list => {"
"  for (const m of [acc.inputs, acc.outputs]) for (const [id, p] of m) if (!list.some(q => q.id === id && q[m === acc.inputs ? 'in' : 'out'])) { p.state = 'disconnected'; m.delete(id); }"
"  for (const q of list) {"
"    if (q.in && !acc.inputs.has(q.id)) acc.inputs.set(q.id, { id: q.id, name: q.name, type: 'input', state: 'connected', onmidimessage: null });"
"    if (q.out && !acc.outputs.has(q.id)) acc.outputs.set(q.id, { id: q.id, name: q.name, type: 'output', state: 'connected', send(d) { post([q.id, d[0] | 0, d[1] | 0, d[2] | 0]); } });"
"  }"
"  if (acc.onstatechange) acc.onstatechange({});"
"};"
"window.petriIn = list => { for (const [id, a, b, c] of list) { const p = acc.inputs.get(id); if (p && p.onmidimessage) p.onmidimessage({ data: [a, b, c] }); } };"
"navigator.requestMIDIAccess = async () => acc;"
"addEventListener('error', e => post('error: ' + e.message + ' ' + (e.filename || '') + ':' + e.lineno));"
"addEventListener('unhandledrejection', e => post('error: ' + e.reason));"
"})();";

@implementation PetriView {
    PetriEar *_ear;
    NSArray<NSDictionary *> *_ports;
    NSMutableArray *_waiting;       // messages on their way to the page
    BOOL _asked;
    os_unfair_lock _lock;
}

- (instancetype)initAsPlugin:(BOOL)plugin {
    if (!(self = [super initWithFrame:CGRectMake(0, 0, 1024, 660)])) return nil;
    _lock = OS_UNFAIR_LOCK_INIT;
    _waiting = [NSMutableArray array];
    self.backgroundColor = UIColor.blackColor;
    WKWebViewConfiguration *conf = [WKWebViewConfiguration new];
    [conf setURLSchemeHandler:[PetriFiles new] forURLScheme:@"petri"];
    conf.mediaTypesRequiringUserActionForPlayback = WKAudiovisualMediaTypeNone;
    _ear = [PetriEar new];
    _ear.view = self;
    [conf.userContentController addScriptMessageHandler:_ear name:@"petri"];
    NSString *js = plugin ? [SHIM stringByAppendingString:@"document.documentElement.classList.add('plugin');"] : SHIM;
    [conf.userContentController addUserScript:[[WKUserScript alloc] initWithSource:js injectionTime:WKUserScriptInjectionTimeAtDocumentStart forMainFrameOnly:YES]];
    _web = [[WKWebView alloc] initWithFrame:self.bounds configuration:conf];
    _web.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleHeight;
    _web.opaque = NO;
    _web.backgroundColor = UIColor.blackColor;
    _web.scrollView.scrollEnabled = NO;
    _web.scrollView.bounces = NO;
    _web.scrollView.contentInsetAdjustmentBehavior = UIScrollViewContentInsetAdjustmentNever;
    _web.navigationDelegate = self;
#if DEBUG
    _web.inspectable = YES;
#endif
    [self addSubview:_web];
    [self open];
    return self;
}

- (void)open { [_web loadRequest:[NSURLRequest requestWithURL:[NSURL URLWithString:@"petri://app/ipad.html"]]]; }
- (void)webViewWebContentProcessDidTerminate:(WKWebView *)web { [self open]; }      // iPadOS needed the memory: start over
- (void)webView:(WKWebView *)web didCommitNavigation:(WKNavigation *)n { [self tellPorts]; }

- (void)setPorts:(NSArray<NSDictionary *> *)ports { _ports = [ports copy]; [self tellPorts]; }
- (void)tellPorts {
    NSData *json = [NSJSONSerialization dataWithJSONObject:_ports ?: @[] options:0 error:nil];
    NSString *list = [[NSString alloc] initWithData:json encoding:NSUTF8StringEncoding];
    [_web evaluateJavaScript:[NSString stringWithFormat:@"window.petriPorts && petriPorts(%@); 0", list] completionHandler:nil];
}

- (void)receive:(uint8_t)a :(uint8_t)b :(uint8_t)c from:(NSString *)port {
    if (a >= 0xF0) return;          // the page has no use for the clock
    os_unfair_lock_lock(&_lock);
    if (_waiting.count < 4000) [_waiting addObject:@[port, @(a), @(b), @(c)]];
    BOOL ask = !_asked;
    _asked = YES;
    os_unfair_lock_unlock(&_lock);
    if (ask) dispatch_async(dispatch_get_main_queue(), ^{ [self pass]; });
}
- (void)pass {
    os_unfair_lock_lock(&_lock);
    NSArray *list = _waiting;
    _waiting = [NSMutableArray array];
    _asked = NO;
    os_unfair_lock_unlock(&_lock);
    NSString *json = [[NSString alloc] initWithData:[NSJSONSerialization dataWithJSONObject:list options:0 error:nil] encoding:NSUTF8StringEncoding];
    [_web evaluateJavaScript:[NSString stringWithFormat:@"window.petriIn && petriIn(%@); 0", json] completionHandler:nil];
}

- (void)again { [_web evaluateJavaScript:@"window.petriAgain && petriAgain(); 0" completionHandler:nil]; }

- (void)heard:(id)body {
    if ([body isKindOfClass:NSString.class]) { NSLog(@"Petri page: %@", body); return; }
    NSArray *m = body;
    if (![m isKindOfClass:NSArray.class] || m.count != 4 || !self.send) return;
    self.send(m[0], [m[1] unsignedCharValue], [m[2] unsignedCharValue], [m[3] unsignedCharValue]);
}
@end
