const FACTS = 'Free to use · No sign-up · Official links only · Nothing about you is stored'

function FactGroup({ hidden = false }: { hidden?: boolean }) {
  return (
    <p className="fact-strip-copy" aria-hidden={hidden ? true : undefined}>
      <span>{FACTS}</span>
      <span aria-hidden="true">
        {' · '}
        {FACTS}
        {' · '}
        {FACTS}
        {' · '}
        {FACTS}
      </span>
    </p>
  )
}

export function FactStrip() {
  return (
    <div className="fact-strip" tabIndex={0}>
      <div className="fact-strip-marquee">
        <div className="fact-strip-track">
          <FactGroup />
          <FactGroup hidden />
        </div>
      </div>
    </div>
  )
}
