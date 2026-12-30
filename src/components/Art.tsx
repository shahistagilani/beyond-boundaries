export function LogoMark({ className = 'h-11 w-11' }: { className?: string }) {
  return (
    <picture>
      <source srcSet="/brand/logo-mark-sm.webp" type="image/webp" />
      <img src="/brand/logo-mark-sm.png" alt="" className={className} width={48} height={44} decoding="async" />
    </picture>
  )
}

export function HeroScene() {
  return (
    <div className="relative mx-auto aspect-[1119/1014] w-full max-w-[13.5rem] sm:max-w-[18rem] lg:max-w-md">
      <picture>
        <source srcSet="/brand/logo-hero-globe.webp" type="image/webp" />
        <img
          src="/brand/logo-hero-globe.png"
          alt=""
          className="absolute inset-0 h-full w-full"
          width={1119}
          height={1014}
          decoding="async"
          fetchPriority="high"
        />
      </picture>
      <svg className="pointer-events-none absolute inset-0 h-full w-full" viewBox="0 0 1119 1014" aria-hidden="true">
        <path
          className="logo-hero-path"
          d="M203 571 C 250 500, 310 430, 390 390 S 530 340, 627 331 S 680 318, 710 300"
          fill="none"
          stroke="#f48f20"
          strokeWidth="13"
          strokeLinecap="round"
        />
        <path
          className="logo-hero-path logo-hero-path-slow"
          d="M203 571 C 270 530, 330 522, 387 534 S 500 545, 545 576 S 575 620, 582 645"
          fill="none"
          stroke="#f48f20"
          strokeWidth="13"
          strokeLinecap="round"
        />
        <circle className="logo-hero-city" cx="203" cy="571" r="18" fill="#f48f20" />
        <circle className="logo-hero-city" cx="387" cy="534" r="14" fill="#f48f20" />
        <circle className="logo-hero-city" cx="582" cy="645" r="12" fill="#f48f20" />
      </svg>
      <picture>
        <source srcSet="/brand/logo-hero-pencil.webp" type="image/webp" />
        <img
          src="/brand/logo-hero-pencil.png"
          alt=""
          className="logo-hero-pencil absolute inset-0 h-full w-full"
          width={1119}
          height={1014}
          decoding="async"
        />
      </picture>
      <span className="sr-only">Students riding a pencil away from a globe</span>
    </div>
  )
}

export function GlobeArt() {
  return (
    <svg className="floaty h-28 w-28" viewBox="0 0 120 120" aria-hidden="true">
      <circle cx="60" cy="60" r="42" fill="#c8f5e4" stroke="#163583" strokeWidth="3" />
      <ellipse cx="60" cy="60" rx="18" ry="42" fill="none" stroke="#163583" strokeWidth="3" />
      <path d="M20 60h80M28 40h64M28 80h64" fill="none" stroke="#163583" strokeWidth="3" />
      <path d="M78 28c10 8 8 18 2 22" fill="none" stroke="#f48f20" strokeWidth="3" strokeLinecap="round" />
    </svg>
  )
}

export function BooksArt() {
  return (
    <svg className="h-24 w-28" viewBox="0 0 140 110" aria-hidden="true">
      <rect x="18" y="68" width="104" height="22" rx="4" fill="#1f4fd6" stroke="#163583" strokeWidth="3" />
      <rect x="26" y="46" width="96" height="22" rx="4" fill="#ffe566" stroke="#163583" strokeWidth="3" />
      <rect x="34" y="24" width="84" height="22" rx="4" fill="#ff8d6e" stroke="#163583" strokeWidth="3" />
    </svg>
  )
}

export function StampArt() {
  return (
    <svg className="h-24 w-24 -rotate-6" viewBox="0 0 100 100" aria-hidden="true">
      <circle cx="50" cy="50" r="36" fill="none" stroke="#163583" strokeWidth="3" strokeDasharray="4 5" />
      <circle cx="50" cy="50" r="26" fill="#fff6e8" stroke="#163583" strokeWidth="3" />
      <path d="M36 52l10 10 20-22" fill="none" stroke="#0f6b52" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

const categoryFills: Record<string, string> = {
  scholarship: '#ffe566',
  grant: '#c8f5e4',
  exchange: '#ddd0ff',
  fellowship: '#ff8d6e',
  conference: '#ffe7c2',
  mun: '#c8f5e4',
  internship: '#ffe566',
  externship: '#ddd0ff',
}

export function CategoryArt({
  category,
  className = 'h-28 w-full',
  title,
}: {
  category: string
  className?: string
  title?: string
}) {
  const fill = categoryFills[category] ?? '#ffe566'
  return (
    <svg className={className} viewBox="0 0 320 140" role="img" aria-label={title ?? `${category} illustration`}>
      <rect x="4" y="4" width="312" height="132" rx="22" fill={fill} stroke="#163583" strokeWidth="3" />
      <circle cx="62" cy="70" r="28" fill="#fffdf8" stroke="#163583" strokeWidth="3" />
      <path d="M50 70h24M62 58v24" stroke="#163583" strokeWidth="3" strokeLinecap="round" />
      <rect x="112" y="38" width="150" height="18" rx="8" fill="#fffdf8" stroke="#163583" strokeWidth="3" />
      <rect x="112" y="66" width="118" height="14" rx="7" fill="#fff6e8" stroke="#163583" strokeWidth="3" />
      <rect x="112" y="90" width="86" height="14" rx="7" fill="#fff6e8" stroke="#163583" strokeWidth="3" />
    </svg>
  )
}

export function Squiggle({ className = '' }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 180 28" aria-hidden="true">
      <path d="M4 16c18-16 28 12 46 0s28 12 46 0 28 12 46 0 24 8 34 2" fill="none" stroke="#163583" strokeWidth="3" strokeLinecap="round" />
    </svg>
  )
}
