export function LogoMark({ className = 'h-10 w-10' }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 64 64" aria-hidden="true">
      <rect x="3" y="3" width="58" height="58" rx="16" fill="#ffe566" stroke="#1a1430" strokeWidth="3" />
      <path d="M12 40c10-16 30-16 40 0" fill="none" stroke="#1a1430" strokeWidth="3" strokeLinecap="round" />
      <path d="M18 28h16l-4 8 14-4-18 16 4-10H16z" fill="#1f4fd6" stroke="#1a1430" strokeWidth="2" strokeLinejoin="round" />
    </svg>
  )
}

export function HeroScene() {
  return (
    <div className="relative mx-auto w-full max-w-[16rem] sm:max-w-md">
      <svg className="floaty w-full" viewBox="0 0 360 320" role="img" aria-label="A student sending a paper plane past a dotted horizon">
        <circle cx="286" cy="58" r="28" fill="#ffe566" stroke="#1a1430" strokeWidth="3" />
        <path d="M20 250c40-18 70-8 110 4s78 8 120-10 70-6 90 8" fill="none" stroke="#1a1430" strokeWidth="3" strokeDasharray="2 10" strokeLinecap="round" />
        <ellipse cx="168" cy="292" rx="120" ry="14" fill="#1a1430" opacity="0.12" />
        <path d="M78 250c8-46 28-78 62-86 8 28 6 58-8 86z" fill="#1f4fd6" stroke="#1a1430" strokeWidth="3" />
        <circle cx="132" cy="118" r="28" fill="#ffd2b8" stroke="#1a1430" strokeWidth="3" />
        <path d="M108 112c8-22 40-24 50-4" fill="#1a1430" />
        <circle cx="124" cy="120" r="3" fill="#1a1430" />
        <circle cx="142" cy="120" r="3" fill="#1a1430" />
        <path d="M126 132c6 6 14 6 20 0" fill="none" stroke="#1a1430" strokeWidth="2.5" strokeLinecap="round" />
        <path d="M150 168c28-8 46 6 52 28" fill="none" stroke="#1a1430" strokeWidth="3" strokeLinecap="round" />
        <path d="M196 176l46-18-10 28 28-6-40 34 8-22-32 8z" fill="#fffdf8" stroke="#1a1430" strokeWidth="3" strokeLinejoin="round" />
        <rect x="214" y="214" width="78" height="54" rx="8" fill="#ff8d6e" stroke="#1a1430" strokeWidth="3" />
        <circle cx="253" cy="241" r="12" fill="none" stroke="#1a1430" strokeWidth="2.5" />
        <path d="M40 70l8 8-8 8-8-8z" fill="#c8f5e4" stroke="#1a1430" strokeWidth="2" />
        <path d="M318 150l6 6-6 6-6-6z" fill="#ddd0ff" stroke="#1a1430" strokeWidth="2" />
      </svg>
      <svg className="pointer-events-none absolute inset-0 h-full w-full" viewBox="0 0 360 320" aria-hidden="true">
        <path d="M8 78 C 70 8, 150 120, 232 36" fill="none" stroke="#1a1430" strokeWidth="2.5" strokeDasharray="1 9" strokeLinecap="round" />
        <g className="plane-flight">
          <path d="M0 0l22-8-6 12 12-2-18 14 3-9-13 3z" fill="#ffe566" stroke="#1a1430" strokeWidth="2" strokeLinejoin="round" />
        </g>
      </svg>
    </div>
  )
}

export function GlobeArt() {
  return (
    <svg className="floaty h-28 w-28" viewBox="0 0 120 120" aria-hidden="true">
      <circle cx="60" cy="60" r="42" fill="#c8f5e4" stroke="#1a1430" strokeWidth="3" />
      <ellipse cx="60" cy="60" rx="18" ry="42" fill="none" stroke="#1a1430" strokeWidth="3" />
      <path d="M20 60h80M28 40h64M28 80h64" fill="none" stroke="#1a1430" strokeWidth="3" />
      <path d="M78 28c10 8 8 18 2 22" fill="none" stroke="#e24b2a" strokeWidth="3" strokeLinecap="round" />
    </svg>
  )
}

export function BooksArt() {
  return (
    <svg className="h-24 w-28" viewBox="0 0 140 110" aria-hidden="true">
      <rect x="18" y="68" width="104" height="22" rx="4" fill="#1f4fd6" stroke="#1a1430" strokeWidth="3" />
      <rect x="26" y="46" width="96" height="22" rx="4" fill="#ffe566" stroke="#1a1430" strokeWidth="3" />
      <rect x="34" y="24" width="84" height="22" rx="4" fill="#ff8d6e" stroke="#1a1430" strokeWidth="3" />
    </svg>
  )
}

export function StampArt() {
  return (
    <svg className="h-24 w-24 -rotate-6" viewBox="0 0 100 100" aria-hidden="true">
      <circle cx="50" cy="50" r="36" fill="none" stroke="#1a1430" strokeWidth="3" strokeDasharray="4 5" />
      <circle cx="50" cy="50" r="26" fill="#fff6e8" stroke="#1a1430" strokeWidth="3" />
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
      <rect x="4" y="4" width="312" height="132" rx="22" fill={fill} stroke="#1a1430" strokeWidth="3" />
      <circle cx="62" cy="70" r="28" fill="#fffdf8" stroke="#1a1430" strokeWidth="3" />
      <path d="M50 70h24M62 58v24" stroke="#1a1430" strokeWidth="3" strokeLinecap="round" />
      <rect x="112" y="38" width="150" height="18" rx="8" fill="#fffdf8" stroke="#1a1430" strokeWidth="3" />
      <rect x="112" y="66" width="118" height="14" rx="7" fill="#fff6e8" stroke="#1a1430" strokeWidth="3" />
      <rect x="112" y="90" width="86" height="14" rx="7" fill="#fff6e8" stroke="#1a1430" strokeWidth="3" />
    </svg>
  )
}

export function Squiggle({ className = '' }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 180 28" aria-hidden="true">
      <path d="M4 16c18-16 28 12 46 0s28 12 46 0 28 12 46 0 24 8 34 2" fill="none" stroke="#1a1430" strokeWidth="3" strokeLinecap="round" />
    </svg>
  )
}
