#import <Cocoa/Cocoa.h>

@interface PetView : NSView
@property NSImageView *imageView;
@property NSArray<NSImage *> *frames;
@property NSTimer *animationTimer;
@property NSInteger frameIndex;
@property NSArray<NSNumber *> *animationSequence;
@property NSPoint dragStart;
@property NSPoint windowStart;
@property BOOL dragging;
@property (copy) dispatch_block_t doubleClicked;
@property (copy) void (^menuRequested)(NSPoint);
- (void)playLaugh;
@end

@implementation PetView
- (instancetype)initWithFrame:(NSRect)frame {
    if ((self = [super initWithFrame:frame])) {
        NSMutableArray *loaded = [NSMutableArray arrayWithCapacity:17];
        // Keep the playback order explicit.  The animation assets are packed as
        // keyframe, in-between, keyframe, ...; relying on directory enumeration
        // can silently leave the app with only the first image after packaging.
        for (NSInteger i = 0; i < 9; i++) {
            NSString *name = [NSString stringWithFormat:@"frame-%03ld", (long)i];
            NSString *path = [NSBundle.mainBundle pathForResource:name ofType:@"png" inDirectory:@"laugh-hd"];
            NSImage *image = path ? [[NSImage alloc] initWithContentsOfFile:path] : nil;
            if (!image) NSLog(@"Missing laugh frame: %@.png", name);
            else [loaded addObject:image];
            if (i < 8) {
                NSString *midName = [NSString stringWithFormat:@"mid-%03ld", (long)i];
                NSString *midPath = [NSBundle.mainBundle pathForResource:midName ofType:@"png" inDirectory:@"laugh-hd"];
                NSImage *midImage = midPath ? [[NSImage alloc] initWithContentsOfFile:midPath] : nil;
                if (!midImage) NSLog(@"Missing laugh in-between: %@.png", midName);
                else [loaded addObject:midImage];
            }
        }
        self.frames = loaded;
        NSMutableArray *sequence = [NSMutableArray arrayWithCapacity:loaded.count];
        for (NSInteger i = 0; i < loaded.count; i++) [sequence addObject:@(i)];
        self.animationSequence = sequence;
        NSLog(@"Loaded %lu laugh frames", (unsigned long)self.frames.count);

        self.imageView = [NSImageView new];
        self.imageView.imageScaling = NSImageScaleProportionallyUpOrDown;
        self.imageView.image = self.frames.firstObject;
        [self addSubview:self.imageView];
    }
    return self;
}

- (void)layout {
    [super layout];
    self.imageView.frame = self.bounds;
}

- (void)mouseDown:(NSEvent *)event {
    [self playLaugh];
    if (event.clickCount == 2 && self.doubleClicked) self.doubleClicked();
    self.dragging = YES;
    self.dragStart = NSEvent.mouseLocation;
    self.windowStart = self.window.frame.origin;
}

- (void)mouseDragged:(NSEvent *)event {
    if (!self.dragging) return;
    NSPoint now = NSEvent.mouseLocation;
    [self.window setFrameOrigin:NSMakePoint(self.windowStart.x + now.x - self.dragStart.x,
                                             self.windowStart.y + now.y - self.dragStart.y)];
}

- (void)mouseUp:(NSEvent *)event {
    self.dragging = NO;
}

- (void)rightMouseDown:(NSEvent *)event {
    if (self.menuRequested) {
        self.menuRequested([self convertPoint:event.locationInWindow fromView:nil]);
    }
}

- (void)playLaugh {
    [self.animationTimer invalidate];
    self.frameIndex = 0;
    self.imageView.image = self.frames.firstObject;
    if (self.frames.count < 2 || self.animationSequence.count < 2) {
        NSLog(@"Laugh animation unavailable: expected 17 frames, found %lu", (unsigned long)self.frames.count);
        return;
    }

    __weak typeof(self) weakSelf = self;
    self.animationTimer = [NSTimer scheduledTimerWithTimeInterval:0.12 repeats:YES block:^(NSTimer *timer) {
        PetView *self = weakSelf;
        if (!self) { [timer invalidate]; return; }
        self.frameIndex += 1;
        if (self.frameIndex >= self.animationSequence.count) {
            [timer invalidate];
            self.animationTimer = nil;
            self.frameIndex = 0;
            self.imageView.image = self.frames.firstObject;
            return;
        }
        NSInteger imageIndex = self.animationSequence[self.frameIndex].integerValue;
        self.imageView.image = self.frames[imageIndex];
    }];
}
@end

@interface PetPanel : NSPanel @end

@implementation PetPanel
- (instancetype)init {
    if ((self = [super initWithContentRect:NSMakeRect(0, 0, 120, 160)
                                  styleMask:NSWindowStyleMaskBorderless | NSWindowStyleMaskNonactivatingPanel
                                    backing:NSBackingStoreBuffered
                                      defer:NO])) {
        self.opaque = NO;
        self.backgroundColor = NSColor.clearColor;
        self.hasShadow = NO;
        self.level = NSFloatingWindowLevel;
        self.hidesOnDeactivate = NO;
        self.collectionBehavior = NSWindowCollectionBehaviorCanJoinAllSpaces |
                                  NSWindowCollectionBehaviorFullScreenAuxiliary |
                                  NSWindowCollectionBehaviorStationary;
    }
    return self;
}
- (BOOL)canBecomeKeyWindow { return NO; }
- (BOOL)canBecomeMainWindow { return NO; }
@end

@interface AppDelegate : NSObject <NSApplicationDelegate>
@property PetPanel *panel;
@property PetView *pet;
@end

@implementation AppDelegate
- (void)applicationDidFinishLaunching:(NSNotification *)notification {
    [NSApp setActivationPolicy:NSApplicationActivationPolicyAccessory];
    self.panel = [PetPanel new];
    self.pet = [[PetView alloc] initWithFrame:NSMakeRect(0, 0, 120, 160)];
    self.panel.contentView = self.pet;
    [self resetPosition];
    [self.panel orderFrontRegardless];

    __weak typeof(self) weakSelf = self;
    self.pet.doubleClicked = ^{ [weakSelf openCodex]; };
    self.pet.menuRequested = ^(NSPoint point) { [weakSelf showMenuAt:point]; };
}

- (void)resetPosition {
    NSRect visible = NSScreen.mainScreen.visibleFrame;
    [self.panel setFrameOrigin:NSMakePoint(NSMaxX(visible) - NSWidth(self.panel.frame) - 24,
                                            NSMinY(visible) + 18)];
}

- (void)openCodex {
    NSArray *paths = @[@"/Applications/Codex.app",
                       [NSHomeDirectory() stringByAppendingPathComponent:@"Applications/Codex.app"]];
    for (NSString *path in paths) {
        if ([NSFileManager.defaultManager fileExistsAtPath:path]) {
            [NSWorkspace.sharedWorkspace openApplicationAtURL:[NSURL fileURLWithPath:path]
                                                 configuration:NSWorkspaceOpenConfiguration.new
                                             completionHandler:nil];
            break;
        }
    }
}

- (void)showMenuAt:(NSPoint)point {
    NSMenu *menu = [NSMenu new];
    [menu addItemWithTitle:@"再笑一次" action:@selector(laughAgain) keyEquivalent:@""];
    [menu addItemWithTitle:@"打开 Codex" action:@selector(openCodex) keyEquivalent:@""];
    [menu addItemWithTitle:@"回到右下角" action:@selector(resetPosition) keyEquivalent:@""];
    [menu addItem:NSMenuItem.separatorItem];
    [menu addItemWithTitle:@"退出奶龙" action:@selector(quit) keyEquivalent:@"q"];
    for (NSMenuItem *item in menu.itemArray) item.target = self;
    [menu popUpMenuPositioningItem:nil atLocation:point inView:self.pet];
}

- (void)laughAgain { [self.pet playLaugh]; }
- (void)quit { [NSApp terminate:nil]; }
@end

int main(int argc, const char *argv[]) {
    @autoreleasepool {
        NSApplication *app = NSApplication.sharedApplication;
        AppDelegate *delegate = [AppDelegate new];
        app.delegate = delegate;
        [app run];
    }
    return 0;
}
