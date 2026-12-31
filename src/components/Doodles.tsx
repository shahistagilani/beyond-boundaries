export function UnderlinedPhrase({ children }: { children: string }) {
  return (
    <span className="doodle-underline">
      {children}
      <svg className="doodle-underline-svg" viewBox="0 0 240 18" preserveAspectRatio="none" aria-hidden="true" focusable="false">
        <path
          className="doodle-underline-path"
          pathLength={1}
          d="M3.5 11.2 C 22 4.4, 41 16.1, 63 9.6 S 104 3.8, 128 12.4 S 171 16.6, 196 8.1 S 222 5.4, 236.5 10.8"
          fill="none"
          stroke="currentColor"
          strokeWidth="3.4"
          strokeLinecap="round"
        />
      </svg>
    </span>
  )
}

export function DoodleArrow({ nudge = false }: { nudge?: boolean }) {
  return (
    <svg
      className={nudge ? 'doodle-arrow doodle-arrow-nudge' : 'doodle-arrow'}
      viewBox="0 0 38 18"
      aria-hidden="true"
      focusable="false"
    >
      <path
        d="M2.4 10.4 C 8.2 8.1, 14.6 11.6, 22.8 8.8"
        fill="none"
        stroke="currentColor"
        strokeWidth="2.6"
        strokeLinecap="round"
      />
      <path
        d="M19.6 3.8 C 23.4 6.2, 28.1 8.1, 34.6 9.2 C 29.2 11.4, 24.8 13.8, 20.4 16.1"
        fill="none"
        stroke="currentColor"
        strokeWidth="2.6"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  )
}

export function DoodleTick() {
  return (
    <svg className="doodle-tick" viewBox="0 0 18 16" aria-hidden="true" focusable="false">
      <path
        d="M2.2 8.6 C 4.1 9.4, 5.6 11.8, 7.1 13.4 C 9.4 9.2, 12.2 5.4, 16.1 2.6"
        fill="none"
        stroke="currentColor"
        strokeWidth="2.4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  )
}
