interface Props {
  term: string
  definition: string
  isFlipped: boolean
  onClick: () => void
}

export default function Flashcard({ term, definition, isFlipped, onClick }: Props) {
  return (
    <div className="card-scene" onClick={onClick}>
      <div className={`card-inner${isFlipped ? ' flipped' : ''}`}>
        <div className="card-face card-front">
          <div className="card-label">Term</div>
          <div className="card-text">{term}</div>
          <div className="card-hint">Click to reveal definition</div>
        </div>
        <div className="card-face card-back">
          <div className="card-label">Definition</div>
          <div className="card-text">{definition}</div>
          <div className="card-hint">Click to flip back</div>
        </div>
      </div>
    </div>
  )
}
