import { formatVerifiedShort } from '../lib/format'
import { DoodleTick } from './Doodles'

export function VerifiedStamp({ verifiedAt }: { verifiedAt?: string | null }) {
  return (
    <p className="verified-stamp">
      <DoodleTick />
      <span>
        Verified
        {verifiedAt ? ` · ${formatVerifiedShort(verifiedAt)}` : ''}
      </span>
    </p>
  )
}
