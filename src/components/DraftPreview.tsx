import { useState } from 'react'
import { OpportunityDetailView } from './OpportunityDetailView'
import type { Opportunity } from '../lib/api'

type Duplicate = {
  id: string
  title: string
  slug: string
  match_reasons?: string[]
}

const SECTIONS: { title: string; fields: { key: string; label: string; dropped?: string[] }[] }[] = [
  {
    title: 'Basics',
    fields: [
      { key: 'title', label: 'Title' },
      { key: 'slug', label: 'Slug' },
      { key: 'category', label: 'Category' },
      { key: 'status', label: 'Status' },
      { key: 'summary', label: 'Summary' },
      { key: 'description', label: 'Description', dropped: ['description'] },
    ],
  },
  {
    title: 'Offered by',
    fields: [
      { key: 'offered_by', label: 'Organiser', dropped: ['offered_by'] },
      { key: 'offered_by_details', label: 'Organiser details', dropped: ['offered_by_details'] },
    ],
  },
  {
    title: 'Eligibility',
    fields: [
      { key: 'women_only', label: 'Women only', dropped: ['women_only'] },
      { key: 'min_age', label: 'Minimum age', dropped: ['min_age'] },
      { key: 'max_age', label: 'Maximum age', dropped: ['max_age'] },
      { key: 'min_class', label: 'Minimum class', dropped: ['min_class'] },
      { key: 'max_class', label: 'Maximum class', dropped: ['max_class'] },
      { key: 'education_levels', label: 'Education levels', dropped: ['education_levels'] },
      { key: 'fields_of_study', label: 'Fields of study', dropped: ['fields_of_study'] },
      { key: 'eligibility_basis', label: 'Eligibility basis', dropped: ['eligibility_basis_code'] },
      { key: 'eligibility_notes', label: 'Eligibility notes', dropped: ['eligibility_notes'] },
    ],
  },
  {
    title: 'Location',
    fields: [
      { key: 'location_mode', label: 'Location mode', dropped: ['location_mode_code'] },
      { key: 'city', label: 'City', dropped: ['city'] },
      { key: 'country', label: 'Country', dropped: ['country'] },
    ],
  },
  {
    title: 'Funding',
    fields: [
      { key: 'funding_type', label: 'Funding type', dropped: ['funding_type_code'] },
      { key: 'funding_amount', label: 'Funding amount', dropped: ['funding_amount'] },
      { key: 'funding_notes', label: 'Funding notes', dropped: ['funding_notes'] },
    ],
  },
  {
    title: 'Dates and timelines',
    fields: [
      { key: 'is_rolling', label: 'Rolling', dropped: ['is_rolling'] },
      { key: 'application_opens', label: 'Applications open', dropped: ['application_opens'] },
      { key: 'application_deadline', label: 'Application deadline', dropped: ['application_deadline'] },
      { key: 'program_start', label: 'Programme start', dropped: ['program_start'] },
      { key: 'program_end', label: 'Programme end', dropped: ['program_end'] },
      { key: 'timeline_notes', label: 'Timeline notes', dropped: ['timeline_notes'] },
    ],
  },
  {
    title: 'Links',
    fields: [
      { key: 'official_url', label: 'Official URL' },
      { key: 'application_url', label: 'Application URL', dropped: ['application_url'] },
    ],
  },
  {
    title: 'Tags',
    fields: [{ key: 'tags', label: 'Tags', dropped: ['tags'] }],
  },
  {
    title: 'Image',
    fields: [
      { key: 'image_url', label: 'Image URL', dropped: ['image_url'] },
      { key: 'image_alt', label: 'Image alt text', dropped: ['image_alt'] },
    ],
  },
  {
    title: 'Notes',
    fields: [
      { key: 'is_verified', label: 'Verified' },
      { key: 'last_verified_at', label: 'Last verified', dropped: ['last_verified_at'] },
      { key: 'eligibility_notes', label: 'Eligibility notes', dropped: ['eligibility_notes'] },
      { key: 'timeline_notes', label: 'Timeline notes', dropped: ['timeline_notes'] },
      { key: 'funding_notes', label: 'Funding notes', dropped: ['funding_notes'] },
    ],
  },
]

function displayValue(draft: Opportunity, key: string) {
  const value = draft[key as keyof Opportunity]
  if (value === null || value === undefined || value === '') return 'Not found'
  if (typeof value === 'boolean') return value ? 'Yes' : 'No'
  if (typeof value === 'object' && value && 'label' in value) return String(value.label)
  return String(value)
}

export function DraftPreview({
  draft,
  duplicates,
  droppedFields,
  busy,
  onSave,
  onEdit,
}: {
  draft: Opportunity
  duplicates: Duplicate[]
  droppedFields: string[]
  busy: boolean
  onSave: () => void
  onEdit: () => void
}) {
  const [tab, setTab] = useState<'admin' | 'student'>('admin')

  return (
    <div className="sticker mt-4 overflow-hidden">
      <div className="flex flex-wrap gap-2 border-b-[3px] border-ink p-4">
        <button className={tab === 'admin' ? 'btn-ink' : 'btn-ghost'} type="button" onClick={() => setTab('admin')}>
          Admin view
        </button>
        <button className={tab === 'student' ? 'btn-ink' : 'btn-ghost'} type="button" onClick={() => setTab('student')}>
          Student view
        </button>
      </div>

      {droppedFields.length > 0 ? (
        <p className="mx-4 mt-4 rounded-2xl border-[3px] border-ink bg-sun px-4 py-3 font-extrabold">
          Dropped or adjusted fields: {droppedFields.join(', ')}
        </p>
      ) : null}
      {duplicates.length > 0 ? (
        <div className="mx-4 mt-4 rounded-2xl border-[3px] border-ink bg-sun px-4 py-3">
          <p className="font-extrabold">Possible duplicates</p>
          <ul className="mt-2 grid gap-1">
            {duplicates.map((item) => (
              <li key={item.id} className="font-semibold">
                {item.title} ({item.slug})
                {item.match_reasons?.length ? ` · ${item.match_reasons.join(', ')}` : ''}
              </li>
            ))}
          </ul>
        </div>
      ) : (
        <p className="mx-4 mt-4 font-semibold text-muted">No duplicates found.</p>
      )}

      {tab === 'admin' ? (
        <div className="grid gap-4 p-4">
          {SECTIONS.map((section) => (
            <section key={section.title} className="rounded-2xl border-[3px] border-ink p-4">
              <h2 className="font-display text-2xl font-extrabold">{section.title}</h2>
              <dl className="mt-3 grid gap-3 sm:grid-cols-2">
                {section.fields.map((field) => {
                  const dropped = field.dropped?.some((name) => droppedFields.includes(name))
                  const value = displayValue(draft, field.key)
                  return (
                    <div key={`${section.title}-${field.key}`} className={dropped ? 'rounded-xl bg-sun p-2' : ''}>
                      <dt className="text-sm font-extrabold">{field.label}</dt>
                      <dd className={`mt-1 whitespace-pre-line ${value === 'Not found' ? 'font-semibold text-muted' : ''}`}>
                        {value}
                      </dd>
                    </div>
                  )
                })}
              </dl>
            </section>
          ))}
        </div>
      ) : (
        <div className="bg-paper">
          <OpportunityDetailView opportunity={draft} previewLabel="Preview — not published" />
        </div>
      )}

      <div className="flex flex-wrap gap-2 border-t-[3px] border-ink p-4">
        <button className="btn-ink" type="button" disabled={busy} onClick={onSave}>
          Save draft
        </button>
        <button className="btn-sun" type="button" disabled={busy} onClick={onEdit}>
          Edit draft
        </button>
      </div>
    </div>
  )
}
