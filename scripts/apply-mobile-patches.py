#!/usr/bin/env python3
"""Apply reproducible mobile UI adaptation and performance patches to the static build.

All original game logic, balance data, assets, and author credits are kept intact.
"""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent


def replace_once(content: str, old: str, new: str, label: str) -> str:
    if new in content:
        print(f"  [skip] already applied: {label}")
        return content
    count = content.count(old)
    if count == 0:
        raise RuntimeError(f"Anchor not found for patch: {label}")
    if count > 1:
        raise RuntimeError(f"Anchor matched {count} times (expected 1) for patch: {label}")
    print(f"  [ok] {label}")
    return content.replace(old, new, 1)


def patch_file(rel_path: str, edits: list[tuple[str, str, str]]) -> None:
    path = ROOT / rel_path
    print(f"Patching {rel_path}...")
    text = path.read_text(encoding="utf-8")
    for label, old, new in edits:
        text = replace_once(text, old, new, label)
    path.write_text(text, encoding="utf-8")


def main() -> int:
    # 1. index.html: include mobile-polish.css, update fork OG/Twitter URLs, lighten font weights & guard onload
    patch_file(
        "index.html",
        [
            (
                "update og:url to fork",
                'content="https://byakko-the-kat.github.io/midnight-gamble/?v=2"',
                'content="https://midnight.komako.moe/?v=2"',
            ),
            (
                "update og:image to fork",
                '<meta property="og:image" content="https://byakko-the-kat.github.io/midnight-gamble/og-image.png?v=5" />',
                '<meta property="og:image" content="https://midnight.komako.moe/og-image.png?v=5" />',
            ),
            (
                "update twitter:image to fork",
                '<meta name="twitter:image" content="https://byakko-the-kat.github.io/midnight-gamble/og-image.png?v=5" />',
                '<meta name="twitter:image" content="https://midnight.komako.moe/og-image.png?v=5" />',
            ),
            (
                "trim unused heavy font weights (async link)",
                'href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600;700&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,400&family=Noto+Sans+SC:wght@400;500;600;700&family=Noto+Serif+SC:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap"\n      rel="stylesheet"\n      media="print"\n      onload="this.media=\'all\'"',
                'href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Newsreader:opsz,wght@6..72,600&family=Noto+Sans+SC:wght@400;600&family=Noto+Serif+SC:wght@600&family=Plus+Jakarta+Sans:wght@500;600;700&display=swap"\n      rel="stylesheet"\n      media="print"\n      onload="this.onload=null;this.media=\'all\'"',
            ),
            (
                "trim unused heavy font weights (noscript)",
                'href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600;700&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,400&family=Noto+Sans+SC:wght@400;500;600;700&family=Noto+Serif+SC:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap"\n        rel="stylesheet"',
                'href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Newsreader:opsz,wght@6..72,600&family=Noto+Sans+SC:wght@400;600&family=Noto+Serif+SC:wght@600&family=Plus+Jakarta+Sans:wght@500;600;700&display=swap"\n        rel="stylesheet"',
            ),
            (
                "link mobile-polish.css after main stylesheet",
                '<link rel="stylesheet" crossorigin href="./assets/index-4z1VZ3wL.css">',
                '<link rel="stylesheet" crossorigin href="./assets/index-4z1VZ3wL.css">\n    <link rel="stylesheet" href="./assets/mobile-polish.css?v=4">',
            ),
        ],
    )

    # 2. vendor-glass-DnOJ-cfp.js: disable heavy DOM->2D-canvas->WebGL2 refraction on mobile/coarse/reduced-motion/low-core devices,
    #    and drop pointermove/animationstart from the document-wide observer trigger list.
    patch_file(
        "assets/vendor-glass-DnOJ-cfp.js",
        [
            (
                "gate WebGL2 DOM-snapshot glass on capable fine-pointer desktops",
                'function Xn(){return typeof window>"u"?null:(ys===void 0&&(ys=Gm()),ys)}',
                'function mgGlassOff(){try{const q=new URLSearchParams(window.location.search).get("glass");if(q==="1")return!1;if(q==="0")return!0;if(window.matchMedia("(max-width: 1023px), (pointer: coarse), (hover: none), (prefers-reduced-motion: reduce)").matches)return!0;const c=navigator.connection;if(c&&c.saveData)return!0;if(typeof navigator.hardwareConcurrency==="number"&&navigator.hardwareConcurrency<=4)return!0}catch{}return!1}function Xn(){return typeof window>"u"?null:(ys===void 0&&(ys=mgGlassOff()?null:Gm()),ys)}',
            ),
            (
                "remove high-frequency pointermove and animationstart from global glass auto-update listeners",
                'n=[[document,["scroll","load","input","pointermove","focusin","transitionstart","animationstart"]],[window,["resize"]]',
                'n=[[document,["scroll","load","input","focusin","transitionstart"]],[window,["resize"]]',
            ),
            (
                "remove animationstart from shadow-root glass observer",
                'for(const r of["scroll","load","transitionstart","animationstart"])e.addEventListener(r,Sh,n)',
                'for(const r of["scroll","load","transitionstart"])e.addEventListener(r,Sh,n)',
            ),
        ],
    )

    # 3. index-AU9lsiLt.js: performance + Home/Gameplay/Clinic/ConfirmDialog mobile UX polish
    patch_file(
        "assets/index-AU9lsiLt.js",
        [
            # Performance: default optical refraction FX to off (reduced-motion) or soft (mobile/touch/low-core)
            (
                "smart default for sensory refraction FX quality",
                'function Nn(){if(typeof window>"u")return"standard";try{const t=window.localStorage.getItem(Wi);if(t==="standard"||t==="soft"||t==="off")return t}catch{}return"standard"}',
                'function Nn(){if(typeof window>"u")return"standard";try{const t=window.localStorage.getItem(Wi);if(t==="standard"||t==="soft"||t==="off")return t;if(window.matchMedia("(prefers-reduced-motion: reduce)").matches)return"off";if(window.matchMedia("(max-width: 1023px), (pointer: coarse), (hover: none)").matches||(typeof navigator.hardwareConcurrency==="number"&&navigator.hardwareConcurrency<=4))return"soft"}catch{}return"standard"}',
            ),
            # Performance: skip mounting opacity-0 idle aurora orb layers (saves 4 full-viewport GPU layers)
            (
                "only render fever/panic aurora orb layers when visible",
                'h&&e.jsxs("div",{className:"absolute inset-0 transition-opacity duration-1000 ease-out",style:{opacity:p},children:[e.jsx("div",{className:"aurora-orb-a absolute -top-[16%] -left-[10%] h-[68vmax] w-[68vmax] rounded-full"',
                'h&&p>.01&&e.jsxs("div",{className:"absolute inset-0 transition-opacity duration-1000 ease-out",style:{opacity:p},children:[e.jsx("div",{className:"aurora-orb-a absolute -top-[16%] -left-[10%] h-[68vmax] w-[68vmax] rounded-full"',
            ),
            (
                "only render anxiety aurora orb layer when visible",
                'h&&e.jsxs("div",{className:"absolute inset-0 transition-opacity duration-1000 ease-out",style:{opacity:T},children:[e.jsx("div",{className:"aurora-orb-b absolute -top-[12%] -right-[12%] h-[66vmax] w-[66vmax] rounded-full"',
                'h&&T>.01&&e.jsxs("div",{className:"absolute inset-0 transition-opacity duration-1000 ease-out",style:{opacity:T},children:[e.jsx("div",{className:"aurora-orb-b absolute -top-[12%] -right-[12%] h-[66vmax] w-[66vmax] rounded-full"',
            ),
            # Performance: preload only 4 tiny frequent UI SFX (~28KB) instead of all 34 audio files (~5MB / ~70MB PCM)
            (
                "lazy-load non-core SFX and inactive BGM stems on demand",
                'preloadAudioAssets(){["tap","clue","clueCritical","swipe","slideConfirm","toast","lightsOn","spooked","coldShower","pep","pushback","bodySignal","condomBreak","bioEscalation","sexMinimalSoft","sexLowTease","sexMediumHeartbeat","sexHighFemale","sexHighMale","sexHighMixed","hospitalNegative","hospitalPositive","win","lose"].forEach(i=>{this.loadAudioBuffer(bi[i])}),Object.keys(ys).forEach(i=>{i!==this.desiredMusicStem&&this.loadAudioBuffer(ys[i])})}',
                'preloadAudioAssets(){["tap","swipe","clue","toast"].forEach(i=>{this.loadAudioBuffer(bi[i])})}',
            ),
            # Performance/battery: suspend AudioContext when tab is hidden, resume when foregrounded
            (
                "suspend AudioContext when page enters background",
                'const P=new On,vi=3200,',
                'const P=new On;typeof document<"u"&&document.addEventListener("visibilitychange",()=>{const t=P.ctx;if(!t)return;document.hidden?t.state==="running"&&t.suspend().catch(()=>{}):P.unlocked&&!P.muted&&t.state==="suspended"&&t.resume().catch(()=>{})});const vi=3200,',
            ),
            # Home carousel: tighten compact spacing & mask for 360px/390px viewports
            (
                "tighten compact home portrait carousel dimensions",
                'compact:{cardWidthClass:"w-[98px]",halfCardWidth:49,containerHeight:162,top:10,spacingX:74,arcY:5.5,maxScale:1.07,scaleStep:.12,dragDivisor:82,preloadAhead:2,containerWidthClass:"w-full",maskImage:"linear-gradient(to right, transparent 0%, black 7%, black 93%, transparent 100%)"}',
                'compact:{cardWidthClass:"w-[98px]",halfCardWidth:46,containerHeight:148,top:10,spacingX:60,arcY:4.5,maxScale:1.06,scaleStep:.13,dragDivisor:82,preloadAhead:1,containerWidthClass:"w-full",maskImage:"linear-gradient(to right, transparent 0%, black 14%, black 86%, transparent 100%)"}',
            ),
            # Performance: keep carousel animation on compositor thread (opacity instead of per-frame CSS filter)
            (
                "replace per-frame img.style.filter with compositor opacity in carousel",
                'const T=.62+c*.36,b=.82+c*.22;s.style.filter=`brightness(${T.toFixed(3)}) saturate(${b.toFixed(3)}) contrast(1.05)`',
                'const T=.56+c*.44;s.style.opacity=T.toFixed(3)',
            ),
            (
                "tag home carousel card class for lighter mobile shadow/flattening",
                'className:`group absolute aspect-[3/4] ${l.cardWidthClass} cursor-pointer overflow-hidden rounded-[14px] border border-white/15 bg-[#131018] text-left shadow-[0_22px_50px_rgba(0,0,0,0.78)] outline-none focus-visible:ring-2 focus-visible:ring-rose-400`',
                'className:`mg-home-carousel-card group absolute aspect-[3/4] ${l.cardWidthClass} cursor-pointer overflow-hidden rounded-[14px] border border-white/15 bg-[#131018] text-left shadow-[0_22px_50px_rgba(0,0,0,0.78)] outline-none focus-visible:ring-2 focus-visible:ring-rose-400`',
            ),
            # Fallback share URL when qs() returns null (keep original author credits Kn/Yn completely untouched!)
            (
                "update fallback share URL to fork",
                'Ws="https://byakko-the-kat.github.io/midnight-gamble/"',
                'Ws="https://midnight.komako.moe/"',
            ),
            # Credit links: comfortable touch target height while preserving author attribution
            (
                "enlarge credit X link touch target",
                'e.jsxs("a",{href:Kn,target:"_blank",rel:"noopener noreferrer",className:"inline-flex items-center gap-1.5 rounded-full border border-white/[0.09] bg-white/[0.03] px-2.5 py-1 font-mono text-[11px] text-[#f5efea]/75 transition hover:border-rose-400/40 hover:bg-white/[0.07] hover:text-white"',
                'e.jsxs("a",{href:Kn,target:"_blank",rel:"noopener noreferrer",className:"mg-credit-link inline-flex items-center gap-1.5 rounded-full border border-white/[0.09] bg-white/[0.03] px-2.5 py-1 font-mono text-[11px] text-[#f5efea]/75 transition hover:border-rose-400/40 hover:bg-white/[0.07] hover:text-white"',
            ),
            (
                "enlarge credit GitHub link touch target",
                'e.jsxs("a",{href:Yn,target:"_blank",rel:"noopener noreferrer",className:"inline-flex items-center gap-1.5 rounded-full border border-white/[0.09] bg-white/[0.03] px-2.5 py-1 font-mono text-[11px] text-[#f5efea]/75 transition hover:border-emerald-400/40 hover:bg-white/[0.07] hover:text-white"',
                'e.jsxs("a",{href:Yn,target:"_blank",rel:"noopener noreferrer",className:"mg-credit-link inline-flex items-center gap-1.5 rounded-full border border-white/[0.09] bg-white/[0.03] px-2.5 py-1 font-mono text-[11px] text-[#f5efea]/75 transition hover:border-emerald-400/40 hover:bg-white/[0.07] hover:text-white"',
            ),
            # Home hero shell, carousel clip, title spacing & mobile subtitle
            (
                "tag home page shell",
                'className:"mx-auto flex w-full max-w-5xl flex-col justify-center gap-3.5 overflow-x-hidden px-4 pt-0 pb-8 sm:gap-5 sm:px-6 lg:min-h-[calc(100dvh-64px)] lg:gap-6 lg:py-6"',
                'className:"mg-home-shell mx-auto flex w-full max-w-5xl flex-col justify-center gap-3.5 px-4 pt-0 pb-8 sm:gap-5 sm:px-6 lg:min-h-[calc(100dvh-64px)] lg:gap-6 lg:py-6"',
            ),
            (
                "fix mobile carousel wrapper clipping & hero title overlap",
                '!h&&e.jsx("div",{className:"-mx-4 overflow-x-hidden sm:-mx-6",children:e.jsx(Ti,{partnerPref:t.partnerPref,locale:a,variant:"compact"})}),e.jsxs("div",{className:"relative z-10 -mt-3.5 space-y-1.5 text-center sm:mt-0 sm:space-y-2.5 lg:text-left",children:[e.jsx("h1",{className:"font-display text-[26px] font-semibold leading-[1.14] tracking-tight text-balance text-[#f5efea] sm:text-3xl lg:text-[42px]",children:f.home.heroTitle}),e.jsx("p",{className:"hidden max-w-md text-sm leading-relaxed text-[#f5efea]/75 sm:mx-auto sm:block lg:mx-0",children:f.home.heroSubtitle})]})',
                '!h&&e.jsx("div",{className:"mg-home-carousel-wrap -mx-4 sm:-mx-6",children:e.jsx(Ti,{partnerPref:t.partnerPref,locale:a,variant:"compact"})}),e.jsxs("div",{className:"mg-home-hero-copy space-y-1 text-center sm:mt-0 sm:space-y-2.5 lg:text-left",children:[e.jsx("h1",{className:"mg-home-hero-title font-display text-[26px] font-semibold leading-[1.14] tracking-tight text-balance text-[#f5efea] sm:text-3xl lg:text-[42px]",children:f.home.heroTitle}),e.jsx("p",{className:"mg-home-hero-sub hidden max-w-md text-sm leading-relaxed text-[#f5efea]/75 sm:mx-auto sm:block lg:mx-0",children:f.home.heroSubtitle})]})',
            ),
            # Home starting kit balanced 2x2 layout on narrow screens
            (
                "balance starting kit row into 2x2 grid on mobile",
                'e.jsxs("div",{className:"flex flex-wrap items-center gap-x-3 gap-y-1 px-0.5 text-[10.5px] text-[#f5efea]/70",children:[e.jsx("span",{className:"font-medium text-[#f5efea]/80",children:a==="zh"?"初始工具：":"Starting kit:"})',
                'e.jsxs("div",{className:"mg-starting-kit flex flex-wrap items-center gap-x-3 gap-y-1 px-0.5 text-[10.5px] text-[#f5efea]/70",children:[e.jsx("span",{className:"font-medium text-[#f5efea]/80",children:a==="zh"?"初始工具：":"Starting kit:"})',
            ),
            # Home bottom utility pills: 3 equal buttons + centered disclaimer row on mobile
            (
                "structure home utility bar cleanly on mobile",
                'className:"flex flex-wrap items-center justify-between gap-2 px-1",children:[e.jsxs("div",{className:"flex flex-wrap items-center gap-1.5",children:[e.jsx(Fe,{material:"clear",size:"sm",tint:.4,icon:e.jsx(Cs,',
                'className:"mg-home-utility-bar flex flex-wrap items-center justify-between gap-2 px-1",children:[e.jsxs("div",{className:"mg-home-utility-primary flex flex-wrap items-center gap-1.5",children:[e.jsx(Fe,{material:"clear",size:"sm",tint:.4,icon:e.jsx(Cs,',
            ),
            (
                "tag home secondary utility actions row",
                'children:f.home.guideBtn})]}),e.jsxs("div",{className:"flex items-center gap-1",children:[e.jsxs("button",{type:"button",onClick:()=>{P.unlock(),P.playSfx("tap"),o()}',
                'children:f.home.guideBtn})]}),e.jsxs("div",{className:"mg-home-utility-secondary flex items-center gap-1",children:[e.jsxs("button",{type:"button",onClick:()=>{P.unlock(),P.playSfx("tap"),o()}',
            ),
            # Gameplay header, HUD status bar, liquid meters
            (
                "tag sticky site header for safe-area and mobile blur tuning",
                '"header",{className:"sticky top-0 z-30 w-full border-b border-white/[0.08] bg-[#07060a]/72 backdrop-blur-xl"',
                '"header",{className:"mg-site-header sticky top-0 z-30 w-full border-b border-white/[0.08] bg-[#07060a]/72 backdrop-blur-xl"',
            ),
            (
                "tag HUD status bar for compact mobile spacing",
                'className:`rounded-[22px]! px-3 py-2 sm:px-4 lg:py-2 ${o?"dual-meltdown-border border-rose-300/80!":""}`',
                'className:`mg-stage-hud rounded-[22px]! px-3 py-2 sm:px-4 lg:py-2 ${o?"dual-meltdown-border border-rose-300/80!":""}`',
            ),
            (
                "tag liquid meter height for mobile viewport balance",
                'className:`relative min-h-[48px] rounded-xl border px-2 py-1.5 transition-colors duration-300 sm:min-h-[50px] sm:px-2.5 sm:py-2 ${m.containerRing} ${u}`',
                'className:`mg-liquid-meter relative min-h-[48px] rounded-xl border px-2 py-1.5 transition-colors duration-300 sm:min-h-[50px] sm:px-2.5 sm:py-2 ${m.containerRing} ${u}`',
            ),
            # Gameplay PortraitCard height, overlay caption spacing, and floating action stack
            (
                "tag portrait card frame for balanced mobile height",
                'className:"relative aspect-[3/4] w-full overflow-hidden rounded-[14px] border border-white/12 bg-[#07060a] shadow-inner select-none"',
                'className:"mg-portrait-frame relative aspect-[3/4] w-full overflow-hidden rounded-[14px] border border-white/12 bg-[#07060a] shadow-inner select-none"',
            ),
            (
                "tag portrait mobile action stack",
                'className:"absolute right-2.5 bottom-3 z-30 flex flex-col items-center gap-2 md:hidden",children:s',
                'className:"mg-portrait-actions absolute right-2.5 bottom-3 z-30 flex flex-col items-center gap-2 md:hidden",children:s',
            ),
            (
                "expand portrait bottom caption safe right clearance on mobile",
                '${s?"pr-[72px] md:pr-4":"pr-3.5 @sm:pr-4"}',
                '${s?"mg-portrait-caption-has-actions pr-[72px] md:pr-4":"pr-3.5 @sm:pr-4"}',
            ),
            # Gameplay mobile container spacing, bottom tab bar gradient scrim, and scroll-to-top on tab switch
            (
                "tag stage shell spacing",
                'className:`relative z-10 mx-auto flex w-full max-w-6xl flex-col gap-2.5 px-3 pt-1.5 pb-40 sm:px-5 md:pb-8 lg:px-6 lg:pb-6 ${ke?"overload-impact":""}`',
                'className:`mg-stage-shell relative z-10 mx-auto flex w-full max-w-6xl flex-col gap-2.5 px-3 pt-1.5 pb-40 sm:px-5 md:pb-8 lg:px-6 lg:pb-6 ${ke?"overload-impact":""}`',
            ),
            (
                "tag mobile stage vertical stack and partner clue card",
                'className:"flex min-w-0 flex-col gap-3 pb-28 md:pb-0",children:[le==="partner"&&e.jsxs(e.Fragment,{children:[e.jsx(Li,{partner:O,difficulty:t.config.difficulty,playerGender:t.config.playerGender,feverLevel:ae,isDualMeltdown:Ce,isSkipLockedByUrge:X,onProbe:o,onSkipPartner:f,onLightboxOpenChange:B}),e.jsx(at,{optics:{mirror:0},tint:.4,blur:6,className:"p-3.5",children:Qe(!1)})]})',
                'className:"mg-stage-stack flex min-w-0 flex-col gap-3 pb-28 md:pb-0",children:[le==="partner"&&e.jsxs(e.Fragment,{children:[e.jsx(Li,{partner:O,difficulty:t.config.difficulty,playerGender:t.config.playerGender,feverLevel:ae,isDualMeltdown:Ce,isSkipLockedByUrge:X,onProbe:o,onSkipPartner:f,onLightboxOpenChange:B}),e.jsx(at,{optics:{mirror:0},tint:.4,blur:6,className:"mg-stage-panel p-3.5",children:Qe(!1)})]})',
            ),
            (
                "add smooth dark scrim under floating mobile bottom tab bar",
                'className:"fixed inset-x-0 bottom-0 z-30 px-3 pb-[max(0.65rem,env(safe-area-inset-bottom))]",children:e.jsx(at,{optics:{mirror:0},tint:.55,blur:10,className:`mx-auto max-w-md rounded-full! p-1! shadow-[0_-8px_32px_rgba(0,0,0,0.6)] ${s?"ring-1 ring-rose-400/70":""}`',
                'className:"mg-bottom-nav-wrap fixed inset-x-0 bottom-0 z-30 px-3 pb-[max(0.65rem,env(safe-area-inset-bottom))]",children:e.jsx(at,{optics:{mirror:0},tint:.55,blur:10,className:`mg-bottom-nav-pill mx-auto max-w-md rounded-full! p-1! shadow-[0_-8px_32px_rgba(0,0,0,0.6)] ${s?"ring-1 ring-rose-400/70":""}`',
            ),
            (
                "reset vertical scroll when switching mobile gameplay tabs while scrolled down",
                'onSelectTab:ue})]})}',
                'onSelectTab:F=>{ue(F),typeof window<"u"&&window.scrollY>64&&window.scrollTo({top:0,behavior:"auto"})}})]})}',
            ),
            # High-risk confirm dialog: prevent ellipsis truncation on narrow screens
            (
                "prevent label truncation in high-risk confirm trigger button",
                '50/60 shadow-[0_10px_28px_rgba(136,19,55,0.42)] hover:border-rose-200/75 hover:shadow-[0_12px_34px_rgba(244,63,94,0.52)]"}`,children:[e.jsx("span",{"aria-hidden":"true",className:"pointer-events-none absolute inset-0 bg-gradient-to-r from-rose-600/85 via-fuchsia-700/75 to-violet-700/85 opacity-25 transition-opacity duration-300 group-hover:opacity-45"}),e.jsx("span",{"aria-hidden":"true",className:"pointer-events-none absolute -left-1/3 top-0 h-full w-1/3 -skew-x-12 bg-gradient-to-r from-transparent via-white/20 to-transparent opacity-0 transition-all duration-700 group-hover:left-[120%] group-hover:opacity-100"}),e.jsxs("span",{className:"relative z-10 flex min-w-0 items-center gap-3",children:[e.jsx("span",{className:"inline-flex size-10 shrink-0 items-center justify-center rounded-xl border border-rose-300/40 bg-rose-500/20 text-rose-200 transition-transform duration-300 group-hover:scale-105",children:e.jsx(hn,{className:"size-5"})}),e.jsxs("span",{className:"min-w-0",children:[e.jsx("span",{className:"block truncate text-sm font-bold tracking-wide text-rose-50 sm:text-[15px]",children:g?n(p?mt.confirmingTitle:mt.buttonTitle):p?f==="zh"?"正在跨越防线…":"Crossing the line…":f==="zh"?"轻触确认 · 越过防线":"Tap to Cross · Liquid Ripple"}),e.jsx("span",{className:"mt-0.5 block truncate text-[11px] font-medium text-rose-200/80",children:g?n(p?mt.confirmingSub:mt.buttonSub):p?f==="zh"?"正在沉入感官暗流…":"Surrendering to impulse…":f==="zh"?"点击确认不戴套继续（后果自负）":"Single tap to proceed unprotected"})]})]}),e.jsxs("span",{className:"relative z-10 inline-flex shrink-0 items-center gap-1.5 rounded-full border border-rose-300/40 bg-white/10 px-3 py-1 text-[11px] font-semibold tracking-wider text-rose-100 uppercase transition group-hover:border-rose-200/70 group-hover:bg-rose-500/30"',
                '50/60 shadow-[0_10px_28px_rgba(136,19,55,0.42)] hover:border-rose-200/75 hover:shadow-[0_12px_34px_rgba(244,63,94,0.52)]"} mg-confirm-trigger`,children:[e.jsx("span",{"aria-hidden":"true",className:"pointer-events-none absolute inset-0 bg-gradient-to-r from-rose-600/85 via-fuchsia-700/75 to-violet-700/85 opacity-25 transition-opacity duration-300 group-hover:opacity-45"}),e.jsx("span",{"aria-hidden":"true",className:"pointer-events-none absolute -left-1/3 top-0 h-full w-1/3 -skew-x-12 bg-gradient-to-r from-transparent via-white/20 to-transparent opacity-0 transition-all duration-700 group-hover:left-[120%] group-hover:opacity-100"}),e.jsxs("span",{className:"relative z-10 flex min-w-0 items-center gap-3",children:[e.jsx("span",{className:"inline-flex size-10 shrink-0 items-center justify-center rounded-xl border border-rose-300/40 bg-rose-500/20 text-rose-200 transition-transform duration-300 group-hover:scale-105",children:e.jsx(hn,{className:"size-5"})}),e.jsxs("span",{className:"min-w-0",children:[e.jsx("span",{className:"mg-confirm-title block text-sm font-bold tracking-wide text-rose-50 sm:text-[15px]",children:g?n(p?mt.confirmingTitle:mt.buttonTitle):p?f==="zh"?"正在跨越防线…":"Crossing the line…":f==="zh"?"轻触确认 · 越过防线":"Tap to Cross · Unprotected"}),e.jsx("span",{className:"mg-confirm-sub mt-0.5 block text-[11px] font-medium text-rose-200/80",children:g?n(p?mt.confirmingSub:mt.buttonSub):p?f==="zh"?"正在沉入感官暗流…":"Surrendering to impulse…":f==="zh"?"点击确认不戴套继续（后果自负）":"Single tap to proceed unprotected"})]})]}),e.jsxs("span",{className:"mg-confirm-badge relative z-10 inline-flex shrink-0 items-center gap-1.5 rounded-full border border-rose-300/40 bg-white/10 px-3 py-1 text-[11px] font-semibold tracking-wider text-rose-100 uppercase transition group-hover:border-rose-200/70 group-hover:bg-rose-500/30"',
            ),
            # Clinic triage & re-test rules accordion touch target (16px -> 44px)
            (
                "expand clinic triage rules accordion hit height to 44px",
                'className:"flex w-full items-center justify-between text-xs text-[#f5efea]/65 transition hover:text-[#f5efea]",children:[e.jsx("span",{children:f==="zh"?"分诊与复查规则说明":"Triage & Re-test Rules"})',
                'className:"mg-clinic-rules-toggle flex w-full items-center justify-between text-xs text-[#f5efea]/70 transition hover:text-[#f5efea]",children:[e.jsx("span",{children:f==="zh"?"分诊与复查规则说明":"Triage & Re-test Rules"})',
            ),
            # Use dynamic viewport height on lazy fallback wrapper
            (
                "replace min-h-screen with min-h-dvh",
                'className:"flex min-h-screen items-center justify-center bg-[#09080d]',
                'className:"flex min-h-dvh items-center justify-center bg-[#09080d]',
            ),
        ],
    )

    # 4. DisclaimerDialog: stop orphan 2-character wrap on badge pill & fix iOS Safari flex-1 height collapse inside h-fit dialog
    patch_file(
        "assets/DisclaimerDialog-B2Dovsi_.js",
        [
            (
                "fix iOS Safari auto-sized scroll dialog layout (disclaimer shell)",
                'className:"w-[min(36rem,calc(100%-1.5rem))]! gap-2.5! overflow-hidden! p-4! text-slate-100 sm:gap-3.5! sm:p-6!"',
                'className:"mg-auto-scroll-dialog w-[min(36rem,calc(100%-1.5rem))]! gap-2.5! overflow-hidden! p-4! text-slate-100 sm:gap-3.5! sm:p-6!"',
            ),
            (
                "fix iOS Safari auto-sized scroll dialog body collapse (disclaimer body)",
                'className:"min-h-0 flex-1 space-y-2 overflow-y-auto overscroll-contain touch-pan-y border-y border-white/10 py-2.5 pr-1 [-webkit-overflow-scrolling:touch]"',
                'className:"mg-auto-scroll-body mg-scroll-disclaimer-body min-h-0 flex-1 space-y-2 overflow-y-auto overscroll-contain touch-pan-y border-y border-white/10 py-2.5 pr-1 [-webkit-overflow-scrolling:touch]"',
            ),
            (
                "prevent awkward orphan wrap on disclaimer badge",
                'e.jsxs("div",{className:"flex shrink-0 items-center justify-between gap-2",children:[e.jsxs("div",{className:"inline-flex items-center gap-2 rounded-full border border-amber-400/35 bg-amber-500/15 px-3 py-1 text-xs font-semibold tracking-wide text-amber-200"',
                'e.jsxs("div",{className:"mg-disclaimer-top flex shrink-0 items-center justify-between gap-2",children:[e.jsxs("div",{className:"mg-disclaimer-badge inline-flex items-center gap-1.5 rounded-full border border-amber-400/35 bg-amber-500/15 px-3 py-1 text-xs font-semibold tracking-wide text-amber-200"',
            ),
        ],
    )

    # 4b. FeedbackAndAutopsyModal: fix same iOS Safari flex-1 height collapse inside h-fit outcome feedback dialog
    patch_file(
        "assets/FeedbackAndAutopsyModal-CsJxdShO.js",
        [
            (
                "fix iOS Safari auto-sized scroll dialog layout (feedback shell)",
                'className:`w-[min(33rem,calc(100%-1.5rem))]! gap-3! overflow-hidden! p-4! text-slate-100 sm:gap-4! sm:p-6! ${(r==null?void 0:r.dialogClass)??""}`',
                'className:`mg-auto-scroll-dialog w-[min(33rem,calc(100%-1.5rem))]! gap-3! overflow-hidden! p-4! text-slate-100 sm:gap-4! sm:p-6! ${(r==null?void 0:r.dialogClass)??""}`',
            ),
            (
                "fix iOS Safari auto-sized scroll dialog body collapse (feedback body)",
                'className:"min-h-0 flex-1 overflow-y-auto overscroll-contain touch-pan-y border-y border-white/10 py-3 pr-1 [-webkit-overflow-scrolling:touch]"',
                'className:"mg-auto-scroll-body mg-scroll-feedback-body min-h-0 flex-1 overflow-y-auto overscroll-contain touch-pan-y border-y border-white/10 py-3 pr-1 [-webkit-overflow-scrolling:touch]"',
            ),
        ],
    )

    # 5. CodexAndAchievementsModal: raise 28px tabs & filter chips to accessible touch targets + defer off-screen card rendering
    patch_file(
        "assets/CodexAndAchievementsModal-BSXiKNgO.js",
        [
            (
                "enlarge reference modal switcher tab hit height",
                'itemClassName:"px-2.5 text-[11px] sm:px-3 sm:text-xs",options:[{value:"codex"',
                'itemClassName:"mg-codex-tab-item px-2.5 text-[11px] sm:px-3 sm:text-xs",options:[{value:"codex"',
            ),
            (
                "enlarge codex sub-category tab hit height",
                'className:"max-w-full flex-nowrap",itemClassName:"px-2 text-[11px] sm:px-3 sm:text-xs",options:[{value:"pathogens"',
                'className:"w-full max-w-full flex-nowrap sm:w-auto",itemClassName:"mg-codex-subtab-item px-2 text-[11px] sm:px-3 sm:text-xs",options:[{value:"pathogens"',
            ),
            (
                "enlarge clue category filter chips",
                'className:`cursor-pointer rounded-full border px-2.5 py-1 text-[11px] font-medium transition ${o===t?"border-cyan-400/60 bg-cyan-500/25 text-cyan-100":"border-white/10 bg-white/[0.04] text-slate-300 hover:bg-white/[0.09]"}`',
                'className:`mg-codex-filter-chip cursor-pointer rounded-full border px-2.5 py-1 text-[11px] font-medium transition ${o===t?"border-cyan-400/60 bg-cyan-500/25 text-cyan-100":"border-white/10 bg-white/[0.04] text-slate-300 hover:bg-white/[0.09]"}`',
            ),
            (
                "add content-visibility:auto to pathogen cards",
                'B.map(t=>{const l=L.has(t.id);return e.jsxs("div",{className:`surface-recessed rounded-2xl border p-4 transition ',
                'B.map(t=>{const l=L.has(t.id);return e.jsxs("div",{className:`mg-lazy-card surface-recessed rounded-2xl border p-4 transition ',
            ),
            (
                "add content-visibility:auto to 221 clue cards",
                'z.map(t=>e.jsxs("div",{className:"surface-recessed rounded-2xl border border-white/15 bg-white/[0.06] p-3.5"',
                'z.map(t=>e.jsxs("div",{className:"mg-lazy-card surface-recessed rounded-2xl border border-white/15 bg-white/[0.06] p-3.5"',
            ),
            (
                "add content-visibility:auto to achievement cards",
                'V.map(t=>{const l=d.has(t.id),w=t.secret&&!l;return e.jsxs("div",{className:`surface-recessed flex items-start gap-3 rounded-2xl border p-4 transition ',
                'V.map(t=>{const l=d.has(t.id),w=t.secret&&!l;return e.jsxs("div",{className:`mg-lazy-card surface-recessed flex items-start gap-3 rounded-2xl border p-4 transition ',
            ),
        ],
    )

    # 6. CyberOverclockConfirmDialog: prevent trigger text truncation & enlarge 32px close button
    patch_file(
        "assets/CyberOverclockConfirmDialog-BJop4Aiw.js",
        [
            (
                "enlarge close button touch target",
                'className:"inline-flex size-8 shrink-0 cursor-pointer items-center justify-center rounded-full bg-white/10 text-slate-200 transition hover:bg-white/20 hover:text-white disabled:pointer-events-none disabled:opacity-45"',
                'className:"mg-icon-close-btn inline-flex size-10 shrink-0 cursor-pointer items-center justify-center rounded-full bg-white/10 text-slate-200 transition hover:bg-white/20 hover:text-white disabled:pointer-events-none disabled:opacity-45"',
            ),
            (
                "prevent label truncation in cyber overclock confirm button",
                'hover:shadow-[0_12px_36px_rgba(244,63,94,0.52)]"}`,children:[e.jsx("span",{"aria-hidden":"true",className:"pointer-events-none absolute inset-0 bg-gradient-to-r from-cyan-500/35 via-sky-500/20 to-rose-600/40 opacity-45 transition-opacity duration-300 group-hover:opacity-75"}),e.jsxs("span",{className:"relative z-10 flex min-w-0 items-center gap-3",children:[e.jsx("span",{className:"inline-flex size-10 shrink-0 items-center justify-center rounded-xl border border-cyan-300/45 bg-cyan-500/20 text-cyan-200 transition-transform duration-300 group-hover:scale-105",children:e.jsx(L,{className:"size-5 text-rose-300"})}),e.jsxs("span",{className:"min-w-0",children:[e.jsx("span",{className:"block truncate text-sm font-bold tracking-wide text-white sm:text-[15px]",children:s(t?a.activatingTitle:a.confirmButtonTitle)}),e.jsx("span",{className:"mt-0.5 block truncate text-[11px] font-medium text-cyan-200/85",children:s(t?a.activatingSub:a.confirmButtonSub)})]})]}),e.jsxs("span",{className:"relative z-10 inline-flex shrink-0 items-center gap-1.5 rounded-full border border-rose-300/50 bg-rose-500/25 px-3 py-1 font-mono text-[10px] font-bold tracking-wider text-rose-100 uppercase"',
                'hover:shadow-[0_12px_36px_rgba(244,63,94,0.52)]"} mg-confirm-trigger`,children:[e.jsx("span",{"aria-hidden":"true",className:"pointer-events-none absolute inset-0 bg-gradient-to-r from-cyan-500/35 via-sky-500/20 to-rose-600/40 opacity-45 transition-opacity duration-300 group-hover:opacity-75"}),e.jsxs("span",{className:"relative z-10 flex min-w-0 items-center gap-3",children:[e.jsx("span",{className:"inline-flex size-10 shrink-0 items-center justify-center rounded-xl border border-cyan-300/45 bg-cyan-500/20 text-cyan-200 transition-transform duration-300 group-hover:scale-105",children:e.jsx(L,{className:"size-5 text-rose-300"})}),e.jsxs("span",{className:"min-w-0",children:[e.jsx("span",{className:"mg-confirm-title block text-sm font-bold tracking-wide text-white sm:text-[15px]",children:s(t?a.activatingTitle:a.confirmButtonTitle)}),e.jsx("span",{className:"mg-confirm-sub mt-0.5 block text-[11px] font-medium text-cyan-200/85",children:s(t?a.activatingSub:a.confirmButtonSub)})]})]}),e.jsxs("span",{className:"mg-confirm-badge relative z-10 inline-flex shrink-0 items-center gap-1.5 rounded-full border border-rose-300/50 bg-rose-500/25 px-3 py-1 font-mono text-[10px] font-bold tracking-wider text-rose-100 uppercase"',
            ),
        ],
    )

    # 7. PortraitLightbox: enlarge 36px close button touch target
    patch_file(
        "assets/PortraitLightbox-BZ5EmHSn.js",
        [
            (
                "enlarge lightbox close button touch target",
                'className:"absolute top-2.5 right-2.5 z-20 inline-flex size-9 cursor-pointer items-center justify-center rounded-full border border-white/25 bg-slate-950/85 text-white shadow-lg backdrop-blur-md transition hover:bg-slate-800"',
                'className:"mg-icon-close-btn absolute top-2.5 right-2.5 z-20 inline-flex size-10 cursor-pointer items-center justify-center rounded-full border border-white/25 bg-slate-950/85 text-white shadow-lg backdrop-blur-md transition hover:bg-slate-800"',
            ),
        ],
    )

    print("\nAll patches applied cleanly.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
