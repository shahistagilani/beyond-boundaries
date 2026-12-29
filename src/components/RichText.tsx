type Props = {
  text: string
  className?: string
}

export function RichText({ text, className = '' }: Props) {
  const paragraphs = text
    .split(/\n{2,}/)
    .map((part) => part.trim())
    .filter(Boolean)

  return (
    <div className={`space-y-3 ${className}`}>
      {paragraphs.map((paragraph, index) => (
        <p key={index} className="leading-relaxed whitespace-pre-line">
          {paragraph}
        </p>
      ))}
    </div>
  )
}
