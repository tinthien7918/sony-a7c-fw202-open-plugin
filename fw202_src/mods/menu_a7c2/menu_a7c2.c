/* MIT License
 * MenuA7C2.mod v4.0: 1:1 Sony A7 IV / A7C II New Vertical Menu Replica for Sony ILCE-7C FW 2.02.
 *
 * Pixel-matched to authentic Sony A7 IV / A7C II UI:
 * - Pure pitch-black top header (Category Name left, Page X/Y right) & bottom bar ([Dial] Page | [MENU] Close).
 * - Col 1 (x=0..56): Full colored Sony category icon blocks (My Menu Gray, Shooting Red,
 *   Movie/Exp Purple, Playback Blue, Network Green, Setup Yellow, Mods Orange) with crisp vector icons.
 * - Col 2 (x=60..280): Colored numbered square badges [1]..[7] + real A7C group names +
 *   SOLID SONY ORANGE (#FF5500) active highlight bar + bottom scroll triangle.
 * - Col 3 (x=284..636): Matte charcoal (#181818), borderless pure-white rows, SOLID SONY ORANGE
 *   focus bar, zero-flash in-place Option Drawer for all Level-2 popups (fixes OK freeze by sending
 *   full PRESS+REL pair + MT_POPUP_SET_ROW), and clean auto-handoff for full sub-screens (Bluetooth, etc.).
 */
#include <stdint.h>

#define A7C2_MAGIC       0x35433741u /* "A7C5" v5 */
#define A7C2_VIS_FLAG    "/tmp_bt/mlv2/a7c2_vis"

#define A7C2_MAX_TABS    7
#define A7C2_PAGE_ROWS   7
#define A7C2_SET_ROWS    6
#define A7C2_ICON_PRIMS  6
#define A7C2_PANEL_BYTES 0x200u
#define A7C2_LABEL_BYTES 0x400u

#define HALIGN_LEFT   0x02066025u
#define HALIGN_CENTER 0x02066026u
#define HALIGN_RIGHT  0x02066027u
#define FONT_SONY_CJK 0x02076000u
#define FONT_SONY_ENG 0x02066005u

/* Verified Sony ILCE-7C FW 2.02 libObj.so (ref base 0x05d00000). */
#define LIBOBJ_REF_BASE     0x05d00000u
#define FN_OP_NEW           (LIBOBJ_REF_BASE + 0x00108c41u)
#define FN_EV_CTOR          (LIBOBJ_REF_BASE + 0x008a02e9u)
#define FN_EVMGR_PUSH       (LIBOBJ_REF_BASE + 0x008a1895u)
#ifdef A7C_FW_203
#define FN_EVMGR_SLOT       (LIBOBJ_REF_BASE + 0x0148d210u)
#define FN_VIEW_MGR_SLOT    (LIBOBJ_REF_BASE + 0x0148d34cu)
#else
#define FN_EVMGR_SLOT       (LIBOBJ_REF_BASE + 0x0148d218u)
#define FN_VIEW_MGR_SLOT    (LIBOBJ_REF_BASE + 0x0148d354u)
#endif
#define FN_WIDGET_CTOR      (LIBOBJ_REF_BASE + 0x006138a1u)
#define FN_PANEL_CTOR       (LIBOBJ_REF_BASE + 0x00164271u)
#define FN_LABEL_CTOR       (LIBOBJ_REF_BASE + 0x001159e1u)
#define FN_WIDGET_SET_LAYER (LIBOBJ_REF_BASE + 0x00613801u)
#define FN_WIDGET_SET_POS   (LIBOBJ_REF_BASE + 0x00613751u)
#define FN_WIDGET_SET_COLOR (LIBOBJ_REF_BASE + 0x00613789u)
#define FN_WIDGET_SET_SCALE (LIBOBJ_REF_BASE + 0x006137a5u)
#define FN_PANEL_SET_SIZE   (LIBOBJ_REF_BASE + 0x001646b3u)
#define FN_PANEL_SET_COLOR  (LIBOBJ_REF_BASE + 0x001641a9u)
#define FN_PANEL_SET_ESIZE  (LIBOBJ_REF_BASE + 0x00164697u)
#define FN_PANEL_SET_ECOLOR (LIBOBJ_REF_BASE + 0x00164173u)
#define FN_LABEL_SET_SIZE   (LIBOBJ_REF_BASE + 0x00116021u)
#define FN_LABEL_SET_TEXT   (LIBOBJ_REF_BASE + 0x0011556fu)
#define FN_LABEL_SET_RESID  (LIBOBJ_REF_BASE + 0x001163a5u)
#define FN_LABEL_GET_RESID  (LIBOBJ_REF_BASE + 0x00115553u)
#define FN_LABEL_SET_HALIGN (LIBOBJ_REF_BASE + 0x001155ddu)
#define FN_LABEL_SET_VALIGN (LIBOBJ_REF_BASE + 0x0011572bu)
#define FN_LABEL_SET_FONT   (LIBOBJ_REF_BASE + 0x0011564fu)
#define FN_LAYER_SET_ACTIVE (LIBOBJ_REF_BASE + 0x00615423u)
#define FN_LAYER_SET_CLEAR  (LIBOBJ_REF_BASE + 0x0061544du)
#define FN_WGT_SET_ANIMATE  (LIBOBJ_REF_BASE + 0x0062cc49u)
#define FN_WGT_ON_ANIMATE   (LIBOBJ_REF_BASE + 0x0062c8ebu)
#define FN_LAYER_MOVE_LAST  (LIBOBJ_REF_BASE + 0x00627629u)
#define FN_ID_GEN           (LIBOBJ_REF_BASE + 0x0063cbfdu)
#define FN_WS_GET_INSTANCE  (LIBOBJ_REF_BASE + 0x00617025u)
#define FN_WS_CREATE_LAYER  (LIBOBJ_REF_BASE + 0x0061723du)
#define FN_WS_GET_LAYER     (LIBOBJ_REF_BASE + 0x00618d49u)
#define FN_WS_DESTROY_LAYER (LIBOBJ_REF_BASE + 0x00618d67u)
#define FN_LABEL_DTOR       (LIBOBJ_REF_BASE + 0x00116411u)
#define FN_PANEL_DTOR       (LIBOBJ_REF_BASE + 0x001641e1u)
#define FN_WIDGET_DTOR      (LIBOBJ_REF_BASE + 0x0061385du)
#define FN_WS_MOUSE_POS     (LIBOBJ_REF_BASE + 0x0061730du)
#define FN_WS_MOUSE_STATE   (LIBOBJ_REF_BASE + 0x00617339u)
#define FN_WGT_LOOKUP       (LIBOBJ_REF_BASE + 0x005f05efu)
#define FN_WGT_INH_MODE     (LIBOBJ_REF_BASE + 0x0062cb0du)
#define FN_WGT_SET_DISP     (LIBOBJ_REF_BASE + 0x001621bdu) /* LayoutableWidgetBase::setDispState(bool) */

/* Verified Sony ILCE-7C FW 2.02 viewUnified2.so (0x155e6000) & CautionConfig.so (0x17000000). */
#define VU2_REF_BASE        0x155e6000u
#define MT_VT_MENU_TAB      (VU2_REF_BASE + 0x00b72540u)
#define MT_VT_VIEW_SETTING  (VU2_REF_BASE + 0x00b15570u)
#define MT_MENU_BINDING     (VU2_REF_BASE + 0x0080090du)
#define MT_MENU_REFRESH     (VU2_REF_BASE + 0x00800ff9u)
#define MT_MENU_REFRESH_TAB (VU2_REF_BASE + 0x00801251u)
#define MT_MENU_MAIN_STATE  (VU2_REF_BASE + 0x007ff9d5u)
#define MT_POPUP_OPEN       (VU2_REF_BASE + 0x007e8fc1u)
#define MT_POPUP_CANCEL     (VU2_REF_BASE + 0x00800db9u)
#define MT_POPUP_UP         (VU2_REF_BASE + 0x00800827u)
#define MT_POPUP_DOWN       (VU2_REF_BASE + 0x00800851u)
#define MT_POPUP_SET_ROW    (VU2_REF_BASE + 0x007ea371u)
#define MT_POPUP_CONFIRM    (VU2_REF_BASE + 0x007e97ebu)
#define MT_POPUP_GET_COUNT  (VU2_REF_BASE + 0x007e9845u)
#define MT_FN_EXISTS        (VU2_REF_BASE + 0x004a487du)

#define CC_REF_BASE         0x17000000u
#define MT_VT_SETTING_NODE  (CC_REF_BASE + 0x00ea8fd8u)
#define MT_NODE_SEL_INDEX   (CC_REF_BASE + 0x00ac753du)
#define MT_NODE_IDX_CHILD   (CC_REF_BASE + 0x00ac74d9u)
#define MT_NODE_SET_SEL_IDX (CC_REF_BASE + 0x00ac7a0fu)

#define KEY_ENTER_PRESS     0x15010042u
#define KEY_ENTER_REL       0x15010041u
#define KEY_UP_PRESS        0x15010052u
#define KEY_UP_REL          0x15010051u
#define KEY_DOWN_PRESS      0x15010062u
#define KEY_DOWN_REL        0x15010061u
#define KEY_RIGHT_PRESS     0x15010072u
#define KEY_RIGHT_REL       0x15010071u
#define KEY_LEFT_PRESS      0x15010082u
#define KEY_LEFT_REL        0x15010081u
#define KEY_WHEEL_CW        0x15010092u
#define KEY_WHEEL_CCW       0x150100a2u
#define KEY_MENU_PRESS      0x150100f2u
#define KEY_MENU_REL        0x150100f1u

enum {
    PNL_BG = 0,
    PNL_COL2_BG = 1,
    PNL_COL3_BG = 2,
    PNL_DIV23 = 3,
    PNL_MORE_DOWN = 4,       /* small white bottom indicator in Col 2 */
    PNL_BTN_CLASSIC = 5,
    PNL_BTN_CLOSE = 6,
    PNL_TAB0 = 7,                                              /* 7..13  (7 colored square icon blocks) */
    PNL_ICON0 = 14,                                            /* 14..55 (7 * 6 = 42 crisp white icon primitives) */
    PNL_PAGE0 = PNL_ICON0 + A7C2_MAX_TABS * A7C2_ICON_PRIMS,   /* 56..62 (7 page rows) */
    PNL_PBADGE0 = PNL_PAGE0 + A7C2_PAGE_ROWS,                  /* 63..69 (7 colored numbered badges [1]..[7]) */
    PNL_ROW0 = PNL_PBADGE0 + A7C2_PAGE_ROWS,                   /* 70..75 (6 setting/option rows) */
    A7C2_NUM_PANELS = PNL_ROW0 + A7C2_SET_ROWS                 /* 76 total panels */
};

enum {
    LBL_TOP_CAT = 0,         /* Top-left: "Shooting" / "Exposure/Color" / etc. */
    LBL_TOP_CNT = 1,         /* Top-right: "2/14" */
    LBL_BOT_CLASSIC = 2,     /* Bottom-left: "Classic" or "< Back" */
    LBL_BOT_CLOSE = 3,       /* Bottom-right: "MENU Close" */
    LBL_PNUM0 = 4,           /* 4..10  (7 badge numbers "1".."14") */
    LBL_PAGE0 = 11,          /* 11..17 (7 real Sony group names) */
    LBL_ROW_NAME0 = 18,      /* 18..23 (6 setting/option names) */
    LBL_ROW_VAL0 = 24,       /* 24..29 (6 setting values / active mark) */
    A7C2_NUM_LABELS = 30
};

#define HIT_NONE        -1
#define HIT_BTN_CLASSIC -2
#define HIT_BTN_CLOSE   -3
#define HIT_TAB_BASE    100
#define HIT_PAGE_BASE   200
#define HIT_ROW_BASE    300

typedef void (*ctor_fn)(void *);
typedef void (*unary_fn)(void *);
typedef void (*bool_fn)(void *, int);
typedef void (*layer_id_fn)(void *, const uint32_t *);
typedef void (*vec2_fn)(void *, const float *);
typedef void (*size_fn)(void *, float, float);
typedef void (*text_fn)(void *, const char *);
typedef void (*u32_fn)(void *, uint32_t);
typedef uint32_t (*get_u32_fn)(void *);
typedef void (*color_fn)(void *, const unsigned char *);
typedef uint32_t (*id_fn)(const char *);
typedef void *(*ws_inst_fn)(void);
typedef void *(*create_layer_fn)(void *, const uint32_t *);
typedef void (*mouse_pos_fn)(const void *, unsigned char, short *, short *);
typedef int (*mouse_state_fn)(const void *, unsigned char, unsigned char);

extern uint32_t a7c2_orig_evq_push(void *queue, void *ev);

struct a7c2_timespec {
    long tv_sec;
    long tv_nsec;
};

struct a7c2_state {
    uint32_t magic;
    int32_t  attached;
    int32_t  visible;
    int32_t  classic_bypass;
    uint32_t tid;
    uint32_t last_tick_ms;
    uint32_t cooldown_until;
    uint32_t pass_key;
    uint32_t pass_id;
    uint32_t pass_until_ms;
    uint32_t hidden_menu;     /* Non-zero while Sony's old PAS_MenuListTab is shifted offscreen */
    int32_t  focus_col;       /* 0 = Col1 Icons, 1 = Col2 Groups, 2 = Col3 Settings, 3 = Option Drawer */
    int32_t  pending_v;
    int32_t  pending_h;
    uint32_t pending_ok;
    uint32_t pending_menu;
    uint32_t last_mode;       /* 1 = main, 2 = popup */
    uint32_t last_tab;
    uint32_t last_page;
    uint32_t last_row;
    uint32_t last_pages_cnt;
    uint32_t last_rows_cnt;
    uint32_t last_pop_top;
    uint32_t last_pop_sel;
    uint32_t last_pop_tot;
    int32_t  last_focus_col;
    int32_t  in_sub;          /* 0 = normal, 1 = waiting 70ms to see popup vs sub-screen, 2 = hidden for sub-screen */
    uint32_t sub_enter_ms;
    uint32_t sub_orig_val;
    uint32_t sub_resume_ms;
    int32_t  page_scroll;
    int32_t  pressed_hit;
    uint32_t touching;
    int32_t  touch_hit;
    uint32_t touch_cancelled;
    uint32_t last_touch_state;
    uint32_t drag_mode;
    int32_t  drag_x0;
    int32_t  drag_y0;
    int32_t  drag_last_y;
    int32_t  drag_accum;
    void    *system;
    void    *layer;
    void    *ticker_layer;
    uint32_t layer_id;
    uint32_t ticker_layer_id;
    uintptr_t orig_ticker_vptr;
    uintptr_t vtable[42];
    uint8_t  panels[A7C2_NUM_PANELS][A7C2_PANEL_BYTES];
    uint8_t  ticker_buf[A7C2_PANEL_BYTES];
    uint8_t  labels[A7C2_NUM_LABELS][A7C2_LABEL_BYTES];
    char     top_cnt[16];
    char     pnum_txt[A7C2_PAGE_ROWS][4];
    char     page_fb[A7C2_PAGE_ROWS][20];
};

_Static_assert(sizeof(struct a7c2_state) <= 81920u, "a7c2_state fits --bss 81920");

extern uint8_t __smod_bss[] __attribute__((visibility("hidden")));
#define A7C2_STATE ((volatile struct a7c2_state *)__smod_bss)

/* Authentic Sony A7 IV / A7C II exact pitch-black & Sony-Orange palette (matched to Photo 2!) */
static const unsigned char C_TRANSPARENT[4] = {  0,   0,   0,   0};
static const unsigned char C_BLACK[4]       = {  0,   0,   0, 255};
static const unsigned char C_COL2_BG[4]     = { 16,  16,  18, 255};
static const unsigned char C_COL3_BG[4]     = { 24,  24,  26, 255};
static const unsigned char C_DIV[4]         = { 48,  48,  52, 255};
static const unsigned char C_SONY_ORANGE[4] = {240,  94,  18, 255}; /* Exact Sony A7 IV / A7C II focus bar! */
static const unsigned char C_ROW_SEL[4]     = { 46,  46,  52, 255}; /* Selected but unfocused column */
static const unsigned char C_ROW_PRESS[4]   = { 72,  72,  80, 255};
static const unsigned char C_BTN_EDGE[4]    = {110, 110, 118, 255};
static const unsigned char C_WHITE[4]       = {255, 255, 255, 255};
static const unsigned char C_SOFT[4]        = {220, 222, 228, 255};
static const unsigned char C_DIM[4]         = {120, 122, 130, 255};
static const unsigned char C_VAL[4]         = {180, 220, 255, 255};

/* Authentic Sony A7 IV / A7C II vertical rail order -> real A7C tabs (1..7) */
const uint8_t RAIL_TO_TAB[A7C2_MAX_TABS] = { 6u, 1u, 2u, 4u, 3u, 5u, 7u };

/* Active (bright) & Idle (deep-tinted) Sony A7 IV / A7C II category square colors */
static const unsigned char C_RAIL_BRIGHT[A7C2_MAX_TABS][4] = {
    { 92,  96, 104, 255}, /* 0: My Menu (Gray) */
    {228,  56,  38, 255}, /* 1: Shooting (Sony Red) */
    {132,  56, 178, 255}, /* 2: Exposure/Movie (Sony Purple) */
    { 36, 108, 212, 255}, /* 3: Playback (Sony Blue) */
    { 32, 146,  92, 255}, /* 4: Network (Sony Green) */
    {196, 144,  24, 255}, /* 5: Setup (Sony Gold/Yellow) */
    {236, 102,  24, 255}  /* 6: Mods (Sony Orange) */
};

static const unsigned char C_RAIL_IDLE[A7C2_MAX_TABS][4] = {
    { 24,  24,  26, 255}, /* 0: My Menu */
    { 54,  18,  16, 255}, /* 1: Shooting */
    { 40,  18,  56, 255}, /* 2: Exposure/Movie */
    { 16,  32,  62, 255}, /* 3: Playback */
    { 14,  44,  28, 255}, /* 4: Network */
    { 56,  42,  12, 255}, /* 5: Setup */
    { 56,  28,  12, 255}  /* 6: Mods */
};

static const char RAIL_TITLES[A7C2_MAX_TABS][16] = {
    "My Menu", "Shooting", "Exposure/Movie", "Playback", "Network", "Setup", "Mods"
};

/* Real Sony A7C FW 2.02 group names for Col 2 (replaces "Page 01..14" with real Sony names!) */
static const char T1_NAMES[14][18] = {
    "Image Quality 1", "Image Quality 2", "Shoot Mode/Drive", "Drive/Interval",
    "AF 1", "AF 2", "Face/Eye AF", "Exposure 1", "Exposure 2", "Exposure 3",
    "Flash", "Color/WB/DRO", "Focus Assist", "Shooting Assist"
};
static const char T2_NAMES[10][18] = {
    "Movie 1", "Movie 2", "Movie 3", "Shutter/Steady",
    "Zoom", "Display/Review 1", "Display/Review 2",
    "Custom Op 1", "Custom Op 2", "Custom Op 3"
};
static const char T3_NAMES[4][18] = {
    "Smartphone/PC", "Bluetooth/Wi-Fi", "Network 3", "Network 4"
};
static const char T4_NAMES[4][18] = {
    "Playback 1", "Playback 2", "Playback 3", "Playback 4"
};
static const char T5_NAMES[7][18] = {
    "Brightness/Disp", "Power/Audio", "USB/HDMI", "Touch/Dial",
    "Media/Format", "File/Folder", "Clock/Version"
};

static const char *get_real_group_name(uint32_t tab1, uint32_t page0, char *fb) {
    if (tab1 == 1u && page0 < 14u) return T1_NAMES[page0];
    if (tab1 == 2u && page0 < 10u) return T2_NAMES[page0];
    if (tab1 == 3u && page0 < 4u)  return T3_NAMES[page0];
    if (tab1 == 4u && page0 < 4u)  return T4_NAMES[page0];
    if (tab1 == 5u && page0 < 7u)  return T5_NAMES[page0];
    if (tab1 == 6u) {
        fb[0] = 'M'; fb[1] = 'y'; fb[2] = ' '; fb[3] = 'M'; fb[4] = 'e'; fb[5] = 'n'; fb[6] = 'u'; fb[7] = ' ';
        fb[8] = (char)('1' + (page0 < 9u ? page0 : 8u)); fb[9] = '\0';
        return fb;
    }
    fb[0] = 'P'; fb[1] = 'a'; fb[2] = 'g'; fb[3] = 'e'; fb[4] = ' ';
    uint32_t n = page0 + 1u;
    if (n >= 10u) { fb[5] = '1'; fb[6] = (char)('0' + (n - 10u)); fb[7] = '\0'; }
    else { fb[5] = (char)('0' + n); fb[6] = '\0'; }
    return fb;
}

static uint32_t tab_to_rail(uint32_t tab1) {
    for (uint32_t i = 0; i < A7C2_MAX_TABS; i++) {
        if (RAIL_TO_TAB[i] == tab1) return i;
    }
    return 1u;
}

static inline long sc3(long nr, long a0, long a1, long a2) {
    register long r0 __asm__("r0") = a0;
    register long r1 __asm__("r1") = a1;
    register long r2 __asm__("r2") = a2;
    register long r7 __asm__("r7") = nr;
    __asm__ volatile("svc 0" : "+r"(r0) : "r"(r1), "r"(r2), "r"(r7) : "memory", "cc");
    return r0;
}

static uint32_t current_tid(void) { return (uint32_t)sc3(224, 0, 0, 0); }

static uint32_t now_ms(void) {
    struct a7c2_timespec ts;
    ts.tv_sec = 0;
    ts.tv_nsec = 0;
    if (sc3(263, 1, (long)&ts, 0) != 0) return 0u;
    uint32_t sec_ms = (uint32_t)ts.tv_sec * 1000u;
    uint32_t nsec_ms = (uint32_t)(((uint64_t)(uint32_t)ts.tv_nsec * 4295ull) >> 32);
    return sec_ms + nsec_ms;
}

static void a7c2_set_vis_flag(int vis) {
    if (vis) {
        long fd = sc3(5, (long)A7C2_VIS_FLAG, 577, 0644);
        if (fd >= 0) sc3(6, fd, 0, 0);
    } else {
        sc3(10, (long)A7C2_VIS_FLAG, 0, 0);
    }
}

static void a7c2_memset(void *dst, uint8_t v, uint32_t n) {
    uint8_t *p = (uint8_t *)dst;
    while (n--) *p++ = v;
}

static void a7c2_memcpy(void *dst, const void *src, uint32_t n) {
    uint8_t *d = (uint8_t *)dst;
    const uint8_t *s = (const uint8_t *)src;
    while (n--) *d++ = *s++;
}

static uint32_t rd32(uint32_t addr, unsigned off) { return *(const volatile uint32_t *)(addr + off); }
static unsigned rd8(uint32_t addr, unsigned off) { return *(const volatile uint8_t *)(addr + off); }

static int32_t clamp_i32(int32_t v, int32_t lo, int32_t hi) {
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
}

static int str_append(char *dst, int pos, int cap, const char *src) {
    while (*src && pos < cap - 1) dst[pos++] = *src++;
    dst[pos] = '\0';
    return pos;
}

static int uint_append(char *dst, int pos, int cap, uint32_t v, int pad2) {
    char tmp[12];
    int n = 0;
    if (v == 0u) {
        tmp[n++] = '0';
    } else {
        while (v > 0u && n < 11) {
            uint32_t q = 0u;
            while (v >= 10u) { v -= 10u; q++; }
            tmp[n++] = (char)('0' + v);
            v = q;
        }
    }
    if (pad2 && n == 1 && pos < cap - 1) dst[pos++] = '0';
    while (n > 0 && pos < cap - 1) dst[pos++] = tmp[--n];
    dst[pos] = '\0';
    return pos;
}

/* Send single native key event with 120ms pass-through window so multi-hop EventQueue::push never swallows it! */
static void push_key_native(volatile struct a7c2_state *s, uint32_t event_id) {
    uint32_t mgr = rd32(FN_EVMGR_SLOT, 0u);
    if (!mgr || !event_id) return;
    s->pass_id = event_id;
    s->pass_until_ms = now_ms() + 120u;
    s->pass_key = 1u;
    void *ev = ((void *(*)(uint32_t))FN_OP_NEW)(16u);
    if (ev) {
        ((void (*)(void *, uint32_t, uint8_t, uint8_t))FN_EV_CTOR)(ev, event_id, 4u, 1u);
        ((void (*)(uint32_t, void *, uint32_t))FN_EVMGR_PUSH)(mgr, ev, 1u);
    }
    s->pass_key = 0u;
}

static void sync_refresh_rows(uint32_t menu) {
    ((void (*)(uint32_t))MT_MENU_BINDING)(menu);
    ((void (*)(uint32_t, uint32_t))MT_MENU_REFRESH)(menu, 0u);
}

static void sync_refresh_full(uint32_t menu) {
    ((void (*)(uint32_t))MT_MENU_BINDING)(menu);
    ((void (*)(uint32_t))MT_MENU_REFRESH_TAB)(menu);
    ((void (*)(uint32_t, uint32_t))MT_MENU_REFRESH)(menu, 0u);
}

static uint32_t find_setting_menu_view(uint32_t menu) {
    uint32_t vid = rd32(menu, 0x14cu);
    uint32_t vm = rd32(FN_VIEW_MGR_SLOT, 0u);
    if (!vm) return 0u;
    int cnt = (int)rd32(vm, 0u);
    uint32_t entries = rd32(vm, 0x20u);
    if (!entries || cnt <= 0 || cnt > 128) return 0u;
    for (int i = 0; i < cnt; i++) {
        uint32_t ent = entries + (uint32_t)i * 16u;
        uint32_t vwrap = rd32(ent, 4u);
        if (!vwrap || rd32(ent, 8u) != vid) continue;
        if (rd32(vwrap, 0u) == MT_VT_VIEW_SETTING) return vwrap;
        uint32_t inner = rd32(vwrap, 0x18u);
        if (inner && rd32(inner, 0u) == MT_VT_VIEW_SETTING) return inner;
    }
    return 0u;
}

static uint32_t lookup_live_menu(volatile struct a7c2_state *s) {
    uint32_t err = ~0u;
    uint32_t (*lookup)(uint32_t, uint32_t, uint32_t, uint32_t *) = (void *)FN_WGT_LOOKUP;
    uint32_t menu = lookup(0xaadca2c7u, 0xdfdc8dddu, 0xa056f604u, &err);
    if (err || !menu || rd32(menu, 0u) != MT_VT_MENU_TAB || rd32(menu, 0x1cu) != menu) return 0u;
    if (rd8(menu, 0x21u) != 2u) return 0u;
    if (!s || s->hidden_menu != menu) {
        int (*inh_mode)(uint32_t) = (void *)FN_WGT_INH_MODE;
        if (inh_mode(menu) > 2) return 0u;
    }
    return menu;
}

static void a7c2_hide_old_menu(volatile struct a7c2_state *s, uint32_t menu, int hide) {
    if (hide) {
        if (menu) {
            const float off[2] = {-2000.0f, 0.0f};
            ((vec2_fn)FN_WIDGET_SET_POS)((void *)menu, off);
            s->hidden_menu = menu;
        }
    } else if (s->hidden_menu) {
        uint32_t cur = lookup_live_menu(s);
        if (cur == s->hidden_menu) {
            const float home[2] = {0.0f, 0.0f};
            ((vec2_fn)FN_WIDGET_SET_POS)((void *)cur, home);
        }
        s->hidden_menu = 0u;
    }
}

static uint32_t detect_menu_mode(volatile struct a7c2_state *s, uint32_t *out_menu) {
    int (*fn_exists)(void) = (void *)MT_FN_EXISTS;
    if (fn_exists()) return 0u;
    uint32_t menu = lookup_live_menu(s);
    if (!menu) return 0u;
    if (out_menu) *out_menu = menu;
    int (*popup_open)(uint32_t) = (void *)MT_POPUP_OPEN;
    if (popup_open(menu + 0xfb20u)) return 2u;
    int (*main_state)(uint32_t) = (void *)MT_MENU_MAIN_STATE;
    if (main_state(menu)) return 1u;
    return 0u;
}

/* ---- Thread-safe Input-thread D-Pad & Wheel Interceptor ---- */
uint32_t a7c2_evq_push_hook(void *queue, void *ev) {
    volatile struct a7c2_state *s = A7C2_STATE;
    if (s->magic == A7C2_MAGIC && ev && !s->pass_key) {
        uint32_t id = *(const volatile uint32_t *)((uintptr_t)ev + 4u);
        if (s->pass_id && id == s->pass_id) {
            if ((int32_t)(now_ms() - s->pass_until_ms) < 0) {
                return a7c2_orig_evq_push(queue, ev);
            }
            s->pass_id = 0u;
        }
        if (s->in_sub == 2 && !s->visible) {
            if (id == KEY_MENU_PRESS) s->sub_resume_ms = 1u;
            return a7c2_orig_evq_push(queue, ev);
        }
        if (s->visible) {
            if (id == KEY_DOWN_PRESS || id == KEY_WHEEL_CW) { s->pending_v++; return 0u; }
            if (id == KEY_UP_PRESS || id == KEY_WHEEL_CCW)  { s->pending_v--; return 0u; }
            if (id == KEY_RIGHT_PRESS)                      { s->pending_h++; return 0u; }
            if (id == KEY_LEFT_PRESS)                       { s->pending_h--; return 0u; }
            if (id == KEY_ENTER_PRESS)                      { s->pending_ok = 1u; return 0u; }
            if (id == KEY_MENU_PRESS)                       { s->pending_menu = 1u; return 0u; }
            if (id == KEY_UP_REL || id == KEY_DOWN_REL ||
                id == KEY_LEFT_REL || id == KEY_RIGHT_REL ||
                id == KEY_ENTER_REL || id == KEY_MENU_REL)  { return 0u; }
        }
    }
    return a7c2_orig_evq_push(queue, ev);
}

/* ---- Widget helpers ---- */
static void place_panel(void *w, int x, int y, int width, int height) {
    const float xy[2] = {(float)x, (float)y};
    ((vec2_fn)FN_WIDGET_SET_POS)(w, xy);
    ((size_fn)FN_PANEL_SET_SIZE)(w, (float)width, (float)height);
}

static void style_panel(void *w, const unsigned char *fill, const unsigned char *edge, float ew) {
    ((color_fn)FN_PANEL_SET_COLOR)(w, fill);
    ((size_fn)FN_PANEL_SET_ESIZE)(w, ew, ew);
    if (edge) ((color_fn)FN_PANEL_SET_ECOLOR)(w, edge);
}

static void place_label_scaled(void *w, int x, int y, int width, int height,
                               float scale, float inv_scale, const unsigned char *tint) {
    const float xy[2] = {(float)x, (float)y};
    const float sc[2] = {scale, scale};
    ((vec2_fn)FN_WIDGET_SET_POS)(w, xy);
    ((size_fn)FN_LABEL_SET_SIZE)(w, (float)width * inv_scale, (float)height * inv_scale);
    ((vec2_fn)FN_WIDGET_SET_SCALE)(w, sc);
    if (tint) ((color_fn)FN_WIDGET_SET_COLOR)(w, tint);
}

static void init_panel(void *buf, uint32_t layer_id) {
    a7c2_memset(buf, 0, A7C2_PANEL_BYTES);
    ((ctor_fn)FN_PANEL_CTOR)(buf);
    ((layer_id_fn)FN_WIDGET_SET_LAYER)(buf, &layer_id);
}

static void init_label(void *buf, uint32_t layer_id, uint32_t halign) {
    a7c2_memset(buf, 0, A7C2_LABEL_BYTES);
    ((ctor_fn)FN_LABEL_CTOR)(buf);
    uint32_t attrs[6] = {
        FONT_SONY_CJK, 0x0207a00fu, 0x0207a000u, halign, 0x02076002u, 0xffffffffu
    };
    a7c2_memcpy((uint8_t *)buf + 0x2b4u, attrs, sizeof(attrs));
    ((u32_fn)FN_LABEL_SET_FONT)(buf, FONT_SONY_CJK);
    if (!*(void *const *)((const uint8_t *)buf + 0x1f4u)) {
        attrs[0] = FONT_SONY_ENG;
        a7c2_memcpy((uint8_t *)buf + 0x2b4u, attrs, sizeof(attrs));
        ((u32_fn)FN_LABEL_SET_FONT)(buf, FONT_SONY_ENG);
    }
    ((u32_fn)FN_LABEL_SET_HALIGN)(buf, halign);
    ((u32_fn)FN_LABEL_SET_VALIGN)(buf, 0x02066029u);
    ((layer_id_fn)FN_WIDGET_SET_LAYER)(buf, &layer_id);
}

static void set_label_from_src(void *dst_lbl, void *src_lbl) {
    uint32_t rid = ((get_u32_fn)FN_LABEL_GET_RESID)(src_lbl);
    if (rid != 0xffffffffu && rid != 0u) {
        ((u32_fn)FN_LABEL_SET_RESID)(dst_lbl, rid);
    } else {
        ((text_fn)FN_LABEL_SET_TEXT)(dst_lbl, "");
    }
}

/* Crisp 6-primitive Sony A7 IV / A7C II white vector icons inside each colored square block (x=8..58, y..y+52) */
static void draw_rail_icon(volatile struct a7c2_state *s, uint32_t slot, int y, const unsigned char *bg) {
    void *p[A7C2_ICON_PRIMS];
    for (uint32_t k = 0; k < A7C2_ICON_PRIMS; k++) {
        p[k] = (void *)s->panels[PNL_ICON0 + slot * A7C2_ICON_PRIMS + k];
        place_panel(p[k], -100, 0, 1, 1);
    }
    int cx = 48, cy = y + 26;
    if (slot == 0u) {
        /* My Menu: Crisp 5-point Star silhouette */
        place_panel(p[0], cx - 2,  cy - 12, 4,  8);   style_panel(p[0], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[1], cx - 12, cy - 4,  24, 4);   style_panel(p[1], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[2], cx - 7,  cy,      14, 5);   style_panel(p[2], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[3], cx - 9,  cy + 4,  6,  7);   style_panel(p[3], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[4], cx + 3,  cy + 4,  6,  7);   style_panel(p[4], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[5], cx - 3,  cy - 2,  6,  4);   style_panel(p[5], bg, C_TRANSPARENT, 0.0f);
    } else if (slot == 1u) {
        /* Shooting: Sony Camera Outline + Viewfinder + Lens Ring + Movie Corner Badge (Photo 2!) */
        place_panel(p[0], cx - 14, cy - 8,  26, 17);  style_panel(p[0], bg, C_WHITE, 2.0f);
        place_panel(p[1], cx - 6,  cy - 12, 10, 5);   style_panel(p[1], bg, C_WHITE, 2.0f);
        place_panel(p[2], cx - 6,  cy - 4,  10, 10);  style_panel(p[2], bg, C_WHITE, 2.0f);
        place_panel(p[3], cx + 5,  cy + 3,  10, 9);   style_panel(p[3], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[4], cx + 7,  cy + 5,  6,  5);   style_panel(p[4], bg, C_TRANSPARENT, 0.0f);
    } else if (slot == 2u) {
        /* Exposure / Movie: Sony +/- Box (Photo 2!) */
        place_panel(p[0], cx - 13, cy - 10, 26, 20);  style_panel(p[0], bg, C_WHITE, 2.0f);
        place_panel(p[1], cx - 10, cy - 5,  8,  2);   style_panel(p[1], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[2], cx - 7,  cy - 8,  2,  8);   style_panel(p[2], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[3], cx + 2,  cy + 3,  8,  2);   style_panel(p[3], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[4], cx - 2,  cy - 5,  2,  10);  style_panel(p[4], C_WHITE, C_TRANSPARENT, 0.0f);
    } else if (slot == 3u) {
        /* Playback: Crisp 16:9 Frame + Tapered Right-Pointing Play Triangle (Photo 2!) */
        place_panel(p[0], cx - 14, cy - 10, 28, 20);  style_panel(p[0], bg, C_WHITE, 2.0f);
        place_panel(p[1], cx - 5,  cy - 6,  3,  12);  style_panel(p[1], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[2], cx - 2,  cy - 4,  3,  8);   style_panel(p[2], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[3], cx + 1,  cy - 2,  3,  4);   style_panel(p[3], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[4], cx + 4,  cy - 1,  2,  2);   style_panel(p[4], C_WHITE, C_TRANSPARENT, 0.0f);
    } else if (slot == 4u) {
        /* Network: Crisp Sony Globe with Equator + Meridian + Parallels (Photo 2!) */
        place_panel(p[0], cx - 11, cy - 11, 22, 22);  style_panel(p[0], bg, C_WHITE, 2.0f);
        place_panel(p[1], cx - 5,  cy - 11, 10, 22);  style_panel(p[1], bg, C_WHITE, 2.0f);
        place_panel(p[2], cx - 11, cy - 1,  22, 2);   style_panel(p[2], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[3], cx - 11, cy - 6,  22, 2);   style_panel(p[3], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[4], cx - 11, cy + 4,  22, 2);   style_panel(p[4], C_WHITE, C_TRANSPARENT, 0.0f);
    } else if (slot == 5u) {
        /* Setup: Crisp Sony Toolbox Briefcase with Handle + Lid Seam + Center Clasp (Photo 2!) */
        place_panel(p[0], cx - 14, cy - 6,  28, 17);  style_panel(p[0], bg, C_WHITE, 2.0f);
        place_panel(p[1], cx - 6,  cy - 11, 12, 6);   style_panel(p[1], bg, C_WHITE, 2.0f);
        place_panel(p[2], cx - 14, cy,      28, 2);   style_panel(p[2], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[3], cx - 3,  cy - 2,  6,  6);   style_panel(p[3], C_WHITE, C_TRANSPARENT, 0.0f);
    } else {
        /* Mods: Crisp 2x2 Plugin Grid */
        place_panel(p[0], cx - 10, cy - 10, 9,  9);   style_panel(p[0], C_WHITE, C_TRANSPARENT, 0.0f);
        place_panel(p[1], cx + 1,  cy - 10, 9,  9);   style_panel(p[1], bg, C_WHITE, 2.0f);
        place_panel(p[2], cx - 10, cy + 1,  9,  9);   style_panel(p[2], bg, C_WHITE, 2.0f);
        place_panel(p[3], cx + 1,  cy + 1,  9,  9);   style_panel(p[3], C_WHITE, C_TRANSPARENT, 0.0f);
    }
}

static void a7c2_sync_page_scroll(volatile struct a7c2_state *s, uint32_t page_sel, uint32_t pages) {
    int32_t p0 = (int32_t)page_sel - 1;
    int32_t max_top = ((int32_t)pages > A7C2_PAGE_ROWS) ? ((int32_t)pages - A7C2_PAGE_ROWS) : 0;
    if (p0 < s->page_scroll) s->page_scroll = p0;
    if (p0 >= s->page_scroll + A7C2_PAGE_ROWS) s->page_scroll = p0 - A7C2_PAGE_ROWS + 1;
    s->page_scroll = clamp_i32(s->page_scroll, 0, max_top);
}

/* ---- Render Pixel-Matched 1:1 Sony A7 IV / A7C II Menu (Photo 2!) ---- */
__attribute__((noinline))
static void a7c2_draw(volatile struct a7c2_state *s, uint32_t mode, uint32_t menu, uint32_t root,
                      uint32_t tab_sel, uint32_t page_sel, uint32_t pages,
                      uint32_t row_sel, uint32_t rows) {
    uint32_t tabs = rd32(root, 8u);
    if (tabs > A7C2_MAX_TABS) tabs = A7C2_MAX_TABS;
    uint32_t r_sel = tab_to_rail(tab_sel);
    const unsigned char *acc = C_RAIL_BRIGHT[r_sel];
    int in_pop = (mode == 2u);
    int fcol = in_pop ? 3 : (int)s->focus_col;

    /* Pure Pitch-Black Shell + Matte Dark Col 2 & Col 3 (widened Col 1 for effortless thumb touch!) */
    place_panel((void *)s->panels[PNL_BG], 0, 0, 640, 480);
    style_panel((void *)s->panels[PNL_BG], C_BLACK, C_TRANSPARENT, 0.0f);
    place_panel((void *)s->panels[PNL_COL2_BG], 90, 46, 204, 376);
    style_panel((void *)s->panels[PNL_COL2_BG], C_COL2_BG, C_TRANSPARENT, 0.0f);
    place_panel((void *)s->panels[PNL_COL3_BG], 295, 46, 339, 376);
    style_panel((void *)s->panels[PNL_COL3_BG], C_COL3_BG, C_TRANSPARENT, 0.0f);
    place_panel((void *)s->panels[PNL_DIV23], 294, 46, 1, 376);
    style_panel((void *)s->panels[PNL_DIV23], C_DIV, C_TRANSPARENT, 0.0f);

    /* ---- Top Bar (Pure Black: Category Title left, Page X/Y right) ---- */
    place_label_scaled((void *)s->labels[LBL_TOP_CAT], 12, 8, 360, 32, 0.88f, 1.136f, C_WHITE);
    if (in_pop) {
        uint32_t cur_btn = menu + 0x9350u + (row_sel > 0u ? (row_sel - 1u) : 0u) * 0x1118u;
        set_label_from_src((void *)s->labels[LBL_TOP_CAT], (void *)(cur_btn + 0x7c8u));
    } else {
        ((text_fn)FN_LABEL_SET_TEXT)((void *)s->labels[LBL_TOP_CAT], RAIL_TITLES[r_sel]);
    }

    char *cnt = (char *)s->top_cnt;
    int cp = uint_append(cnt, 0, 16, page_sel, 0);
    cp = str_append(cnt, cp, 16, "/");
    uint_append(cnt, cp, 16, pages, 0);
    place_label_scaled((void *)s->labels[LBL_TOP_CNT], 500, 8, 128, 32, 0.88f, 1.136f, C_WHITE);
    ((text_fn)FN_LABEL_SET_TEXT)((void *)s->labels[LBL_TOP_CNT], cnt);

    /* ---- Bottom Bar (Authentic Sony A7 IV / A7C II: [Classic / < Back] | [MENU Close]) ---- */
    place_panel((void *)s->panels[PNL_BTN_CLASSIC], 12, 434, 114, 34);
    style_panel((void *)s->panels[PNL_BTN_CLASSIC],
                s->pressed_hit == HIT_BTN_CLASSIC ? C_ROW_PRESS : C_BLACK, C_BTN_EDGE, 1.0f);
    place_label_scaled((void *)s->labels[LBL_BOT_CLASSIC], 14, 437, 110, 28, 0.76f, 1.316f, C_SOFT);
    ((text_fn)FN_LABEL_SET_TEXT)((void *)s->labels[LBL_BOT_CLASSIC], in_pop ? "< Back" : "Classic");

    place_panel((void *)s->panels[PNL_BTN_CLOSE], 484, 434, 144, 34);
    style_panel((void *)s->panels[PNL_BTN_CLOSE],
                s->pressed_hit == HIT_BTN_CLOSE ? C_ROW_PRESS : C_BLACK, C_BTN_EDGE, 1.0f);
    place_label_scaled((void *)s->labels[LBL_BOT_CLOSE], 486, 437, 140, 28, 0.78f, 1.282f, C_WHITE);
    ((text_fn)FN_LABEL_SET_TEXT)((void *)s->labels[LBL_BOT_CLOSE], "MENU Close");

    /* ---- Column 1: Widened Colored Square Sony Category Icon Blocks (x=10..86, y=46..420) ---- */
    for (uint32_t i = 0; i < A7C2_MAX_TABS; i++) {
        int y = 46 + (int)i * 53;
        int is_act = (i == r_sel);
        int is_foc = (is_act && fcol == 0);
        int is_prs = (s->pressed_hit == HIT_TAB_BASE + (int)i);
        if (RAIL_TO_TAB[i] <= tabs) {
            const unsigned char *bg = is_prs ? C_ROW_PRESS : (is_foc ? C_SONY_ORANGE : (is_act ? C_RAIL_BRIGHT[i] : C_RAIL_IDLE[i]));
            place_panel((void *)s->panels[PNL_TAB0 + i], 10, y, 76, 52);
            style_panel((void *)s->panels[PNL_TAB0 + i], bg, is_foc ? C_WHITE : C_TRANSPARENT, is_foc ? 1.0f : 0.0f);
            draw_rail_icon(s, i, y, bg);
        } else {
            place_panel((void *)s->panels[PNL_TAB0 + i], -100, 0, 1, 1);
            for (uint32_t k = 0; k < A7C2_ICON_PRIMS; k++) place_panel((void *)s->panels[PNL_ICON0 + i * A7C2_ICON_PRIMS + k], -100, 0, 1, 1);
        }
    }

    /* ---- Column 2: Colored Numbered Badges [1]..[14] + Real Group Names + Sony Orange Focus ---- */
    for (int r = 0; r < A7C2_PAGE_ROWS; r++) {
        int pidx = s->page_scroll + r;
        int y = 50 + r * 52;
        if (pidx >= 0 && (uint32_t)pidx < pages) {
            int is_act = ((uint32_t)pidx + 1u == page_sel);
            int is_foc = (is_act && fcol == 1);
            int is_prs = (!in_pop && s->pressed_hit == HIT_PAGE_BASE + r);
            const unsigned char *bg = is_prs ? C_ROW_PRESS : (is_foc ? C_SONY_ORANGE : (is_act ? C_ROW_SEL : C_COL2_BG));

            place_panel((void *)s->panels[PNL_PAGE0 + r], 94, y, 196, 48);
            style_panel((void *)s->panels[PNL_PAGE0 + r], bg, C_TRANSPARENT, 0.0f);

            /* Colored numbered square badge [1], [2], [3]... (Photo 2 exact!) */
            place_panel((void *)s->panels[PNL_PBADGE0 + r], 99, y + 10, 24, 28);
            style_panel((void *)s->panels[PNL_PBADGE0 + r], acc, C_TRANSPARENT, 0.0f);

            char *nt = (char *)s->pnum_txt[r];
            uint_append(nt, 0, 4, (uint32_t)pidx + 1u, 0);
            place_label_scaled((void *)s->labels[LBL_PNUM0 + r], 99, y + 10, 24, 28, 0.72f, 1.389f, C_WHITE);
            ((text_fn)FN_LABEL_SET_TEXT)((void *)s->labels[LBL_PNUM0 + r], nt);

            const char *gname = get_real_group_name(tab_sel, (uint32_t)pidx, (char *)s->page_fb[r]);
            place_label_scaled((void *)s->labels[LBL_PAGE0 + r], 128, y + 10, 160, 28,
                               0.75f, 1.333f, is_act ? C_WHITE : (in_pop ? C_DIM : C_SOFT));
            ((text_fn)FN_LABEL_SET_TEXT)((void *)s->labels[LBL_PAGE0 + r], gname);
        } else {
            place_panel((void *)s->panels[PNL_PAGE0 + r], -200, 0, 1, 1);
            place_panel((void *)s->panels[PNL_PBADGE0 + r], -200, 0, 1, 1);
            place_label_scaled((void *)s->labels[LBL_PNUM0 + r], -200, 0, 1, 1, 0.72f, 1.389f, C_DIM);
            place_label_scaled((void *)s->labels[LBL_PAGE0 + r], -200, 0, 1, 1, 0.75f, 1.333f, C_DIM);
        }
    }

    /* Small white scroll-more bar at bottom of Col 2 if more pages below */
    if ((uint32_t)(s->page_scroll + A7C2_PAGE_ROWS) < pages) {
        place_panel((void *)s->panels[PNL_MORE_DOWN], 180, 417, 24, 4);
        style_panel((void *)s->panels[PNL_MORE_DOWN], C_WHITE, C_TRANSPARENT, 0.0f);
    } else {
        place_panel((void *)s->panels[PNL_MORE_DOWN], -50, 0, 1, 1);
    }

    /* ---- Column 3: Settings List OR In-Place Option Drawer (Solid Sony Orange Focus!) ---- */
    if (in_pop) {
        uint32_t popup = menu + 0xfb20u;
        int (*popup_get_count)(uint32_t) = (void *)MT_POPUP_GET_COUNT;
        int total_i = popup_get_count(popup);
        unsigned total = (total_i > 0) ? (unsigned)total_i : 0u;
        unsigned vis_cnt = rd8(popup, 0x6480u);
        unsigned top = rd8(popup, 0x648cu);
        unsigned sel = rd8(popup, 0x648du);
        if (vis_cnt > A7C2_SET_ROWS) vis_cnt = A7C2_SET_ROWS;

        for (unsigned r = 0; r < A7C2_SET_ROWS; r++) {
            int y = 52 + (int)r * 60;
            if (r < vis_cnt && top + r < total) {
                int is_act = (r == sel);
                int is_prs = (s->pressed_hit == HIT_ROW_BASE + (int)r);
                const unsigned char *bg = is_prs ? C_ROW_PRESS : (is_act ? C_SONY_ORANGE : C_COL3_BG);
                place_panel((void *)s->panels[PNL_ROW0 + r], 300, y, 330, 54);
                style_panel((void *)s->panels[PNL_ROW0 + r], bg, C_TRANSPARENT, 0.0f);

                place_label_scaled((void *)s->labels[LBL_ROW_NAME0 + r], 312, y + 12, 262, 30,
                                   0.82f, 1.220f, C_WHITE);
                set_label_from_src((void *)s->labels[LBL_ROW_NAME0 + r], (void *)(popup + 0x1070u + r * 0x398u));

                place_label_scaled((void *)s->labels[LBL_ROW_VAL0 + r], 578, y + 12, 44, 30,
                                   0.78f, 1.282f, C_WHITE);
                ((text_fn)FN_LABEL_SET_TEXT)((void *)s->labels[LBL_ROW_VAL0 + r], is_act ? "OK" : "");
            } else {
                place_panel((void *)s->panels[PNL_ROW0 + r], -400, 0, 1, 1);
                place_label_scaled((void *)s->labels[LBL_ROW_NAME0 + r], -400, 0, 1, 1, 0.82f, 1.22f, C_DIM);
                place_label_scaled((void *)s->labels[LBL_ROW_VAL0 + r], -400, 0, 1, 1, 0.78f, 1.28f, C_DIM);
            }
        }
        return;
    }

    for (uint32_t r = 0; r < A7C2_SET_ROWS; r++) {
        int y = 52 + (int)r * 60;
        if (r < rows) {
            int is_act = (r + 1u == row_sel);
            int is_foc = (is_act && fcol == 2);
            int is_prs = (s->pressed_hit == HIT_ROW_BASE + (int)r);
            const unsigned char *bg = is_prs ? C_ROW_PRESS : (is_foc ? C_SONY_ORANGE : (is_act ? C_ROW_SEL : C_COL3_BG));
            uint32_t btn = menu + 0x9350u + r * 0x1118u;

            place_panel((void *)s->panels[PNL_ROW0 + r], 300, y, 330, 54);
            style_panel((void *)s->panels[PNL_ROW0 + r], bg, C_TRANSPARENT, 0.0f);

            place_label_scaled((void *)s->labels[LBL_ROW_NAME0 + r], 310, y + 12, 206, 30,
                               0.78f, 1.282f, C_WHITE);
            set_label_from_src((void *)s->labels[LBL_ROW_NAME0 + r], (void *)(btn + 0x7c8u));

            place_label_scaled((void *)s->labels[LBL_ROW_VAL0 + r], 518, y + 12, 106, 30,
                               0.75f, 1.333f, is_foc ? C_WHITE : C_VAL);
            set_label_from_src((void *)s->labels[LBL_ROW_VAL0 + r], (void *)(btn + 0xb60u));
        } else {
            place_panel((void *)s->panels[PNL_ROW0 + r], -400, 0, 1, 1);
            place_label_scaled((void *)s->labels[LBL_ROW_NAME0 + r], -400, 0, 1, 1, 0.78f, 1.282f, C_DIM);
            place_label_scaled((void *)s->labels[LBL_ROW_VAL0 + r], -400, 0, 1, 1, 0.75f, 1.333f, C_DIM);
        }
    }
}

static int a7c2_hit_test(int x, int y) {
    if (x >= 0 && x <= 140 && y >= 426 && y <= 479) return HIT_BTN_CLASSIC;
    if (x >= 470 && x <= 639 && y >= 426 && y <= 479) return HIT_BTN_CLOSE;
    if (x >= 0 && x <= 90 && y >= 40 && y <= 425) {
        int dy = y - 46;
        if (dy < 0) dy = 0;
        int idx = 0;
        while (dy >= 53 && idx < A7C2_MAX_TABS - 1) { dy -= 53; idx++; }
        return HIT_TAB_BASE + idx;
    }
    if (x >= 91 && x <= 294 && y >= 44 && y <= 425) {
        int dy = y - 50;
        if (dy < 0) dy = 0;
        int idx = 0;
        while (dy >= 52 && idx < A7C2_PAGE_ROWS - 1) { dy -= 52; idx++; }
        return HIT_PAGE_BASE + idx;
    }
    if (x >= 295 && x <= 639 && y >= 44 && y <= 425) {
        int dy = y - 52;
        if (dy < 0) dy = 0;
        int idx = 0;
        while (dy >= 60 && idx < A7C2_SET_ROWS - 1) { dy -= 60; idx++; }
        return HIT_ROW_BASE + idx;
    }
    return HIT_NONE;
}

static void a7c2_set_visible(volatile struct a7c2_state *s, uint32_t menu, int vis) {
    if (vis) {
        a7c2_hide_old_menu(s, menu, 1);
    } else {
        a7c2_hide_old_menu(s, 0u, 0);
    }
    if (s->visible == vis) return;
    s->visible = vis;
    a7c2_set_vis_flag(vis);
    if (s->layer) {
        if (vis) ((unary_fn)FN_LAYER_MOVE_LAST)(s->layer);
        ((bool_fn)FN_LAYER_SET_ACTIVE)(s->layer, vis ? 1 : 0);
    }
    s->pressed_hit = HIT_NONE;
    s->touching = 0u;
    s->drag_mode = 0u;
    s->pending_v = 0;
    s->pending_h = 0;
    s->pending_ok = 0u;
    s->pending_menu = 0u;
    if (vis) s->last_touch_state = 0u;
}

/* Confirm popup option cleanly (exact match to MenuTouchFull.mod: single KEY_ENTER_PRESS, zero hang!). */
static void a7c2_confirm_popup_option(volatile struct a7c2_state *s, uint32_t menu, unsigned r) {
    uint32_t popup = menu + 0xfb20u;
    unsigned top = rd8(popup, 0x648cu);
    unsigned tgt_item = top + r;
    ((void (*)(uint32_t, uint32_t))MT_POPUP_SET_ROW)(popup, r);
    *(volatile uint32_t *)(menu + 0x1fcu) = tgt_item;
    uint32_t view = find_setting_menu_view(menu);
    if (view) {
        *(volatile uint32_t *)(view + 0x16cu) = tgt_item;
        push_key_native(s, KEY_ENTER_PRESS);
    } else {
        ((void (*)(uint32_t))MT_POPUP_CONFIRM)(popup);
    }
    s->last_mode = 0u; /* Force immediate redraw when popup closes and new value appears */
}

static void a7c2_tick(void *self) {
    volatile struct a7c2_state *s = A7C2_STATE;
    if (s->magic != A7C2_MAGIC || !s->attached) return;
    if (self != (void *)s->ticker_buf || current_tid() != s->tid) return;

    uint32_t now = now_ms();
    if ((now - s->last_tick_ms) < 8u) return;
    s->last_tick_ms = now;

    uint32_t menu = 0u;
    uint32_t mode = detect_menu_mode(s, &menu);
    if (!mode || !menu) {
        if (!lookup_live_menu(s)) {
            s->hidden_menu = 0u;
            s->classic_bypass = 0;
            s->in_sub = 0;
            s->sub_resume_ms = 0u;
            s->focus_col = 1;
        }
        a7c2_set_visible(s, 0u, 0);
        return;
    }

    /* Zero-flash handoff: wait up to 300ms after ENTER to see if popup opened (stay visible!) or sub-screen opened (hide!) */
    if (s->in_sub == 1) {
        if (mode == 2u) {
            /* Standard Level-2 Popup opened -> ZERO FLASH (old menu offscreen)! Morph Col 3 to Option Drawer! */
            s->in_sub = 0;
        } else if ((now - s->sub_enter_ms) >= 350u) {
            uint32_t btn = menu + 0x9350u + (s->last_row > 0u ? (s->last_row - 1u) : 0u) * 0x1118u;
            uint32_t cur_val = ((get_u32_fn)FN_LABEL_GET_RESID)((void *)(btn + 0xb60u));
            if (cur_val != s->sub_orig_val) {
                /* Instant inline toggle (e.g. On/Off) -> stay visible & redraw new value! */
                s->in_sub = 0;
                s->last_row = 0u;
            } else {
                /* Full Sony sub-screen (Bluetooth, Smartphone, Format, etc.) -> restore old menu & hide cleanly! */
                s->in_sub = 2;
                s->sub_resume_ms = 0u;
                a7c2_set_visible(s, 0u, 0);
                return;
            }
        } else {
            a7c2_hide_old_menu(s, menu, 1);
            return;
        }
    } else if (s->in_sub == 2) {
        if (mode == 2u) {
            s->in_sub = 0;
            s->sub_resume_ms = 0u;
        } else if (s->sub_resume_ms == 1u) {
            s->sub_resume_ms = now + 150u;
            return;
        } else if (s->sub_resume_ms > 1u && (int32_t)(now - s->sub_resume_ms) >= 0) {
            s->in_sub = 0;
            s->sub_resume_ms = 0u;
        } else {
            a7c2_set_visible(s, 0u, 0);
            return;
        }
    }

    if (s->classic_bypass) {
        a7c2_set_visible(s, 0u, 0);
        return;
    }

    uint32_t root = rd32(menu, 0x186acu);
    if (!root || rd32(root, 0u) != MT_VT_SETTING_NODE) {
        a7c2_set_visible(s, 0u, 0);
        return;
    }

    int (*selected_index)(uint32_t, unsigned *) = (void *)MT_NODE_SEL_INDEX;
    int (*indexed_child)(uint32_t, unsigned, uint32_t *) = (void *)MT_NODE_IDX_CHILD;
    int (*set_selected_index)(uint32_t, unsigned) = (void *)MT_NODE_SET_SEL_IDX;

    unsigned tabs = rd32(root, 8u), tab_sel = 0u;
    if (tabs < 1u || tabs > A7C2_MAX_TABS ||
        selected_index(root, &tab_sel) != 1 || tab_sel < 1u || tab_sel > tabs) {
        a7c2_set_visible(s, 0u, 0);
        return;
    }

    if (tab_sel == 7u) {
        a7c2_set_visible(s, 0u, 0);
        return;
    }

    uint32_t tab_node = 0u;
    if (indexed_child(root, tab_sel, &tab_node) != 1 || !tab_node || !rd32(tab_node, 0u)) {
        a7c2_set_visible(s, 0u, 0);
        return;
    }
    unsigned pages = rd32(tab_node, 8u), page_sel = 0u;
    uint32_t page_node = 0u;
    if (pages < 1u || pages > 32u ||
        selected_index(tab_node, &page_sel) != 1 || page_sel < 1u || page_sel > pages ||
        indexed_child(tab_node, page_sel, &page_node) != 1 || !page_node || !rd32(page_node, 0u)) {
        a7c2_set_visible(s, 0u, 0);
        return;
    }
    unsigned rows = rd32(page_node, 8u), row_sel = 0u;
    if (rows < 1u || rows > A7C2_SET_ROWS || selected_index(page_node, &row_sel) != 1) {
        row_sel = 1u;
    }

    uint32_t pop_top = 0u, pop_sel = 0u, pop_tot = 0u;
    if (mode == 2u) {
        uint32_t popup = menu + 0xfb20u;
        int (*popup_get_count)(uint32_t) = (void *)MT_POPUP_GET_COUNT;
        int ti = popup_get_count(popup);
        pop_tot = (ti > 0) ? (uint32_t)ti : 0u;
        pop_top = rd8(popup, 0x648cu);
        pop_sel = rd8(popup, 0x648du);
        if (pop_tot < 1u) {
            a7c2_set_visible(s, 0u, 0);
            return;
        }
    }

    int need_redraw = 0;
    if (!s->visible) {
        s->page_scroll = 0;
        if (s->focus_col < 0 || s->focus_col > 2) s->focus_col = 1;
        a7c2_sync_page_scroll(s, page_sel, pages);
        a7c2_draw(s, mode, menu, root, tab_sel, page_sel, pages, row_sel, rows);
        a7c2_set_visible(s, menu, 1);
        s->last_mode = mode;
        s->last_tab = tab_sel;
        s->last_page = page_sel;
        s->last_row = row_sel;
        s->last_pages_cnt = pages;
        s->last_rows_cnt = rows;
        s->last_pop_top = pop_top;
        s->last_pop_sel = pop_sel;
        s->last_pop_tot = pop_tot;
        s->last_focus_col = s->focus_col;
        s->cooldown_until = now + 40u;
        return;
    }

    /* Keep old menu hidden at GPU level while MenuA7C2 is active */
    a7c2_hide_old_menu(s, menu, 1);

    /* ---- 1. Hardware D-Pad & Wheel (1:1 Sony A7 IV / A7C II 3-Column Nav) ---- */
    if (s->pending_menu) {
        s->pending_menu = 0u;
        s->pending_v = 0;
        s->pending_h = 0;
        s->pending_ok = 0u;
        if (mode == 2u) {
            uint32_t view = find_setting_menu_view(menu);
            if (view) push_key_native(s, KEY_MENU_PRESS);
            else ((void (*)(uint32_t))MT_POPUP_CANCEL)(menu);
            s->cooldown_until = now + 140u;
            return;
        }
        a7c2_set_visible(s, 0u, 0);
        push_key_native(s, KEY_MENU_PRESS);
        s->cooldown_until = now + 200u;
        return;
    }

    int32_t pv = s->pending_v;
    int32_t ph = s->pending_h;
    uint32_t pok = s->pending_ok;
    s->pending_v = 0;
    s->pending_h = 0;
    s->pending_ok = 0u;

    if (mode == 2u) {
        uint32_t popup = menu + 0xfb20u;
        uint32_t view = find_setting_menu_view(menu);
        if (ph < 0) {
            if (view) push_key_native(s, KEY_MENU_PRESS);
            else ((void (*)(uint32_t))MT_POPUP_CANCEL)(menu);
            s->cooldown_until = now + 140u;
            return;
        }
        if (pv != 0) {
            void (*popup_up)(uint32_t) = (void *)MT_POPUP_UP;
            void (*popup_down)(uint32_t) = (void *)MT_POPUP_DOWN;
            while (pv > 0) { popup_down(menu); pv--; }
            while (pv < 0) { popup_up(menu); pv++; }
            if (view) *(volatile uint32_t *)(view + 0x16cu) = rd32(menu, 0x1fcu);
            need_redraw = 1;
        }
        if (pok) {
            a7c2_confirm_popup_option(s, menu, rd8(popup, 0x648du));
            s->cooldown_until = now + 160u;
            return;
        }
    } else {
        if (ph < 0) {
            if (s->focus_col > 0) { s->focus_col--; need_redraw = 1; }
        } else if (ph > 0) {
            if (s->focus_col < 2) { s->focus_col++; need_redraw = 1; }
            else pok = 1u;
        }
        if (pv != 0) {
            if (s->focus_col == 0) {
                int32_t r = (int32_t)tab_to_rail(tab_sel) + pv;
                while (r < 0) r += A7C2_MAX_TABS;
                while (r >= A7C2_MAX_TABS) r -= A7C2_MAX_TABS;
                unsigned tgt = RAIL_TO_TAB[r];
                if (tgt <= tabs) {
                    *(volatile uint8_t *)(menu + 0x1d8u) = 0u;
                    if (set_selected_index(root, tgt) == 1) {
                        sync_refresh_full(menu);
                        if (tgt == 7u) { a7c2_set_visible(s, 0u, 0); return; }
                        s->last_tab = 0u;
                    }
                }
            } else if (s->focus_col == 1) {
                int32_t np = (int32_t)page_sel + pv;
                if (np < 1) np = (int32_t)pages;
                if (np > (int32_t)pages) np = 1;
                if ((unsigned)np != page_sel && set_selected_index(tab_node, (unsigned)np) == 1) {
                    sync_refresh_full(menu);
                    s->last_page = 0u;
                }
            } else {
                int32_t nr = (int32_t)row_sel + pv;
                if (nr < 1) nr = (int32_t)rows;
                if (nr > (int32_t)rows) nr = 1;
                if ((unsigned)nr != row_sel && set_selected_index(page_node, (unsigned)nr) == 1) {
                    sync_refresh_rows(menu);
                    s->last_row = 0u;
                }
            }
        }
        if (pok) {
            if (s->focus_col < 2) {
                s->focus_col++;
                need_redraw = 1;
            } else {
                uint32_t btn = menu + 0x9350u + (row_sel > 0u ? (row_sel - 1u) : 0u) * 0x1118u;
                s->sub_orig_val = ((get_u32_fn)FN_LABEL_GET_RESID)((void *)(btn + 0xb60u));
                s->sub_enter_ms = now;
                s->last_row = row_sel;
                s->in_sub = 1; /* Stay visible for 70ms: zero flash if popup! */
                push_key_native(s, KEY_ENTER_PRESS);
                return;
            }
        }
    }

    if (mode != s->last_mode || tab_sel != s->last_tab || page_sel != s->last_page ||
        row_sel != s->last_row || pages != s->last_pages_cnt || rows != s->last_rows_cnt ||
        pop_top != s->last_pop_top || pop_sel != s->last_pop_sel || pop_tot != s->last_pop_tot ||
        s->focus_col != s->last_focus_col) {
        if (tab_sel != s->last_tab) s->page_scroll = 0;
        a7c2_sync_page_scroll(s, page_sel, pages);
        s->last_mode = mode;
        s->last_tab = tab_sel;
        s->last_page = page_sel;
        s->last_row = row_sel;
        s->last_pages_cnt = pages;
        s->last_rows_cnt = rows;
        s->last_pop_top = pop_top;
        s->last_pop_sel = pop_sel;
        s->last_pop_tot = pop_tot;
        s->last_focus_col = s->focus_col;
        need_redraw = 1;
        if (s->layer) ((unary_fn)FN_LAYER_MOVE_LAST)(s->layer);
    }

    if (s->cooldown_until && (int32_t)(now - s->cooldown_until) < 0) {
        if (need_redraw) a7c2_draw(s, mode, menu, root, tab_sel, page_sel, pages, row_sel, rows);
        return;
    }
    s->cooldown_until = 0u;

    /* ---- 2. Always-Active Touchscreen ---- */
    short x = 32767, y = 32767;
    ((mouse_pos_fn)FN_WS_MOUSE_POS)(s->system, 0u, &x, &y);
    int state = ((mouse_state_fn)FN_WS_MOUSE_STATE)(s->system, 0u, 0u);

    if (state == 5) {
        s->last_touch_state = 5u;
        if (x >= 0 && x < 640 && y >= 0 && y < 480) {
            int hit = a7c2_hit_test((int)x, (int)y);
            if (!s->touching) {
                s->touching = 1u;
                s->touch_hit = hit;
                s->touch_cancelled = (hit == HIT_NONE) ? 1u : 0u;
                s->drag_mode = 0u;
                s->drag_x0 = (int32_t)x;
                s->drag_y0 = (int32_t)y;
                s->drag_last_y = (int32_t)y;
                s->drag_accum = 0;
                /* Instant zero-latency category switch on finger-down for Col 1 icons! */
                if (mode == 1u && hit >= HIT_TAB_BASE && hit < HIT_TAB_BASE + A7C2_MAX_TABS) {
                    unsigned tgt = RAIL_TO_TAB[hit - HIT_TAB_BASE];
                    s->touch_cancelled = 1u;
                    if (tgt <= tabs) {
                        s->focus_col = 1;
                        if (tgt != tab_sel || rd8(menu, 0x1d8u)) {
                            *(volatile uint8_t *)(menu + 0x1d8u) = 0u;
                            if (tgt == tab_sel || set_selected_index(root, tgt) == 1) sync_refresh_full(menu);
                        }
                        if (tgt == 7u) { a7c2_set_visible(s, 0u, 0); return; }
                        s->page_scroll = 0;
                        s->last_tab = 0u;
                        return;
                    }
                }
                if (s->pressed_hit != hit) { s->pressed_hit = hit; need_redraw = 1; }
            } else if (mode == 1u && s->touch_hit >= HIT_PAGE_BASE && s->touch_hit < HIT_PAGE_BASE + A7C2_PAGE_ROWS) {
                int32_t total_dy = (int32_t)y - s->drag_y0;
                if (!s->drag_mode && (total_dy >= 12 || total_dy <= -12)) {
                    s->drag_mode = 1u; s->touch_cancelled = 1u; s->pressed_hit = HIT_NONE; need_redraw = 1;
                }
                if (s->drag_mode == 1u) {
                    int32_t step_dy = (int32_t)y - s->drag_last_y;
                    s->drag_last_y = (int32_t)y;
                    s->drag_accum += step_dy;
                    int32_t max_top = ((int32_t)pages > A7C2_PAGE_ROWS) ? ((int32_t)pages - A7C2_PAGE_ROWS) : 0;
                    while (s->drag_accum <= -26) {
                        s->drag_accum += 26;
                        if (s->page_scroll < max_top) { s->page_scroll++; need_redraw = 1; }
                    }
                    while (s->drag_accum >= 26) {
                        s->drag_accum -= 26;
                        if (s->page_scroll > 0) { s->page_scroll--; need_redraw = 1; }
                    }
                }
            } else if (mode == 2u && s->touch_hit >= HIT_ROW_BASE && s->touch_hit < HIT_ROW_BASE + A7C2_SET_ROWS) {
                int32_t total_dy = (int32_t)y - s->drag_y0;
                if (!s->drag_mode && (total_dy >= 12 || total_dy <= -12)) {
                    s->drag_mode = 2u; s->touch_cancelled = 1u; s->pressed_hit = HIT_NONE; need_redraw = 1;
                }
                if (s->drag_mode == 2u) {
                    void (*popup_up)(uint32_t) = (void *)MT_POPUP_UP;
                    void (*popup_down)(uint32_t) = (void *)MT_POPUP_DOWN;
                    int32_t step_dy = (int32_t)y - s->drag_last_y;
                    s->drag_last_y = (int32_t)y;
                    s->drag_accum += step_dy;
                    while (s->drag_accum <= -26) { s->drag_accum += 26; popup_down(menu); need_redraw = 1; }
                    while (s->drag_accum >= 26)  { s->drag_accum -= 26; popup_up(menu); need_redraw = 1; }
                    uint32_t view = find_setting_menu_view(menu);
                    if (view) *(volatile uint32_t *)(view + 0x16cu) = rd32(menu, 0x1fcu);
                }
            } else {
                int32_t dx = (int32_t)x - s->drag_x0;
                int32_t dy = (int32_t)y - s->drag_y0;
                if (dx > 20 || dx < -20 || dy > 20 || dy < -20) {
                    s->touch_cancelled = 1u;
                    if (s->pressed_hit != HIT_NONE) { s->pressed_hit = HIT_NONE; need_redraw = 1; }
                }
            }
        }
    } else if (s->touching) {
        s->last_touch_state = (uint32_t)state;
        s->drag_mode = 0u;
        int hit = s->touch_hit;
        uint32_t cancelled = s->touch_cancelled;
        s->touching = 0u;
        s->touch_hit = HIT_NONE;
        if (s->pressed_hit != HIT_NONE) { s->pressed_hit = HIT_NONE; need_redraw = 1; }

        if (!cancelled && hit != HIT_NONE) {
            if (mode == 2u) {
                uint32_t popup = menu + 0xfb20u;
                uint32_t view = find_setting_menu_view(menu);
                if (hit == HIT_BTN_CLASSIC || hit == HIT_BTN_CLOSE || hit < HIT_ROW_BASE) {
                    if (view) push_key_native(s, KEY_MENU_PRESS);
                    else ((void (*)(uint32_t))MT_POPUP_CANCEL)(menu);
                    s->cooldown_until = now + 80u;
                    return;
                } else if (hit >= HIT_ROW_BASE && hit < HIT_ROW_BASE + A7C2_SET_ROWS) {
                    unsigned r = (unsigned)(hit - HIT_ROW_BASE);
                    unsigned vis_cnt = rd8(popup, 0x6480u);
                    unsigned top = rd8(popup, 0x648cu);
                    if (r < vis_cnt && top + r < pop_tot) {
                        a7c2_confirm_popup_option(s, menu, r);
                        s->cooldown_until = now + 80u;
                        return;
                    }
                }
            } else {
                if (hit == HIT_BTN_CLASSIC) {
                    s->classic_bypass = 1;
                    a7c2_set_visible(s, 0u, 0);
                    return;
                } else if (hit == HIT_BTN_CLOSE) {
                    a7c2_set_visible(s, 0u, 0);
                    push_key_native(s, KEY_MENU_PRESS);
                    s->cooldown_until = now + 120u;
                    return;
                } else if (hit >= HIT_TAB_BASE && hit < HIT_TAB_BASE + A7C2_MAX_TABS) {
                    unsigned tgt = RAIL_TO_TAB[hit - HIT_TAB_BASE];
                    if (tgt <= tabs) {
                        s->focus_col = 1;
                        if (tgt != tab_sel || rd8(menu, 0x1d8u)) {
                            *(volatile uint8_t *)(menu + 0x1d8u) = 0u;
                            if (tgt == tab_sel || set_selected_index(root, tgt) == 1) sync_refresh_full(menu);
                        }
                        if (tgt == 7u) { a7c2_set_visible(s, 0u, 0); return; }
                        s->page_scroll = 0;
                        s->last_tab = 0u;
                        return;
                    }
                } else if (hit >= HIT_PAGE_BASE && hit < HIT_PAGE_BASE + A7C2_PAGE_ROWS) {
                    int pidx = s->page_scroll + (hit - HIT_PAGE_BASE);
                    if (pidx >= 0 && (uint32_t)pidx < pages) {
                        s->focus_col = 2;
                        unsigned tgt_p = (unsigned)pidx + 1u;
                        if (tgt_p != page_sel) {
                            if (set_selected_index(tab_node, tgt_p) == 1) {
                                sync_refresh_full(menu);
                                s->last_page = 0u;
                            }
                        } else {
                            need_redraw = 1;
                        }
                    }
                } else if (hit >= HIT_ROW_BASE && hit < HIT_ROW_BASE + (int)rows) {
                    unsigned r = (unsigned)(hit - HIT_ROW_BASE);
                    s->focus_col = 2;
                    if (r + 1u != row_sel) {
                        if (set_selected_index(page_node, r + 1u) == 1) sync_refresh_rows(menu);
                    }
                    uint32_t btn = menu + 0x9350u + r * 0x1118u;
                    s->sub_orig_val = ((get_u32_fn)FN_LABEL_GET_RESID)((void *)(btn + 0xb60u));
                    s->sub_enter_ms = now;
                    s->last_row = r + 1u;
                    s->in_sub = 1; /* Stay visible for 70ms -> zero flash on popup! */
                    push_key_native(s, KEY_ENTER_PRESS);
                    return;
                }
            }
        }
    } else {
        s->last_touch_state = (uint32_t)state;
    }

    if (need_redraw) {
        a7c2_draw(s, mode, menu, root, tab_sel, page_sel, pages, row_sel, rows);
    }
}

static void a7c2_destroy_layer(void *sys, uint32_t id) {
    if (!sys || !id) return;
    if (((create_layer_fn)FN_WS_GET_LAYER)(sys, (const uint32_t *)&id)) {
        ((create_layer_fn)FN_WS_DESTROY_LAYER)(sys, (const uint32_t *)&id);
    }
}

static void a7c2_teardown(volatile struct a7c2_state *s) {
    if (!s->attached) return;
    a7c2_hide_old_menu(s, 0u, 0);
    a7c2_set_vis_flag(0);
    if (s->layer) ((bool_fn)FN_LAYER_SET_ACTIVE)(s->layer, 0);
    if (s->ticker_layer) ((bool_fn)FN_LAYER_SET_ACTIVE)(s->ticker_layer, 0);
    ((bool_fn)FN_WGT_SET_ANIMATE)((void *)s->ticker_buf, 0);
    for (int i = A7C2_NUM_LABELS - 1; i >= 0; i--) {
        ((unary_fn)FN_LABEL_DTOR)((void *)s->labels[i]);
    }
    for (int i = A7C2_NUM_PANELS - 1; i >= 0; i--) {
        ((unary_fn)FN_PANEL_DTOR)((void *)s->panels[i]);
    }
    if (s->orig_ticker_vptr) *(uintptr_t **)s->ticker_buf = (uintptr_t *)s->orig_ticker_vptr;
    ((unary_fn)FN_WIDGET_DTOR)((void *)s->ticker_buf);
    a7c2_destroy_layer(s->system, s->layer_id);
    a7c2_destroy_layer(s->system, s->ticker_layer_id);
    s->attached = 0;
    s->visible = 0;
    s->layer = 0;
    s->ticker_layer = 0;
}

int a7c2_life(int on) {
    volatile struct a7c2_state *s = A7C2_STATE;
    if (!on) {
        if (s->magic == A7C2_MAGIC) {
            a7c2_teardown(s);
            s->magic = 0u;
        }
        return 0;
    }

    if (s->magic == A7C2_MAGIC && s->attached) return 0;

    a7c2_memset((void *)s, 0, sizeof(*s));
    void *sys = ((ws_inst_fn)FN_WS_GET_INSTANCE)();
    if ((uintptr_t)sys < 0x10000u) return -1;

    s->system = sys;
    s->tid = current_tid();
    s->focus_col = 1;
    s->pressed_hit = HIT_NONE;
    s->touch_hit = HIT_NONE;

    s->layer_id = ((id_fn)FN_ID_GEN)("A7C2_MENU_UI_V4");
    a7c2_destroy_layer(sys, s->layer_id);
    s->layer = ((create_layer_fn)FN_WS_CREATE_LAYER)(sys, (const uint32_t *)&s->layer_id);
    if (!s->layer) return -2;
    ((bool_fn)FN_LAYER_SET_ACTIVE)(s->layer, 0);
    ((bool_fn)FN_LAYER_SET_CLEAR)(s->layer, 1);

    for (int i = 0; i < A7C2_NUM_PANELS; i++) {
        init_panel((void *)s->panels[i], s->layer_id);
    }

    for (int i = 0; i < A7C2_NUM_LABELS; i++) {
        uint32_t ha = HALIGN_LEFT;
        if (i == LBL_TOP_CNT || (i >= LBL_ROW_VAL0 && i < LBL_ROW_VAL0 + A7C2_SET_ROWS)) {
            ha = HALIGN_RIGHT;
        } else if (i == LBL_BOT_CLASSIC || i == LBL_BOT_CLOSE ||
                   (i >= LBL_PNUM0 && i < LBL_PNUM0 + A7C2_PAGE_ROWS)) {
            ha = HALIGN_CENTER;
        }
        init_label((void *)s->labels[i], s->layer_id, ha);
    }

    a7c2_memset((void *)s->ticker_buf, 0, A7C2_PANEL_BYTES);
    ((ctor_fn)FN_WIDGET_CTOR)((void *)s->ticker_buf);
    uintptr_t *orig_vt = *(uintptr_t *const *)s->ticker_buf;
    if (!orig_vt || orig_vt[32] != (uintptr_t)FN_WGT_ON_ANIMATE) return -3;
    s->orig_ticker_vptr = (uintptr_t)orig_vt;
    a7c2_memcpy((void *)s->vtable, orig_vt - 2, sizeof(s->vtable));
    s->vtable[34] = (uintptr_t)a7c2_tick;
    *(uintptr_t **)s->ticker_buf = (uintptr_t *)s->vtable + 2;

    s->ticker_layer_id = ((id_fn)FN_ID_GEN)("A7C2_MENU_TICK_V4");
    a7c2_destroy_layer(sys, s->ticker_layer_id);
    s->ticker_layer = ((create_layer_fn)FN_WS_CREATE_LAYER)(sys, (const uint32_t *)&s->ticker_layer_id);
    if (!s->ticker_layer) return -4;
    ((bool_fn)FN_LAYER_SET_CLEAR)(s->ticker_layer, 0);
    ((layer_id_fn)FN_WIDGET_SET_LAYER)((void *)s->ticker_buf, (const uint32_t *)&s->ticker_layer_id);
    ((bool_fn)FN_LAYER_SET_ACTIVE)(s->ticker_layer, 1);

    s->attached = 1;
    s->magic = A7C2_MAGIC;
    ((bool_fn)FN_WGT_SET_ANIMATE)((void *)s->ticker_buf, 1);
    return 0;
}
