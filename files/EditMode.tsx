import type { Card } from '../types'

interface Props {
  cards: Card[]
  onUpdate: (cards: Card[]) => void
}

export default function EditMode({ cards, onUpdate }: Props) {
  function updateCard(index: number, field: keyof Card, value: string) {
    onUpdate(cards.map((card, i) => (i === index ? { ...card, [field]: value } : card)))
  }

  function addCard() {
    onUpdate([...cards, { term: '', definition: '' }])
  }

  function deleteCard(index: number) {
    onUpdate(cards.filter((_, i) => i !== index))
  }

  return (
    <div id="editMode">
      <div className="col-headers">
        <span>Term</span>
        <span>Definition</span>
      </div>
      <div id="columnContainer">
        {cards.map((card, i) => (
          <div className="term-group" key={i}>
            <div className="col">
              <input
                type="text"
                placeholder="Term"
                value={card.term}
                onChange={e => updateCard(i, 'term', e.target.value)}
              />
            </div>
            <div className="col">
              <input
                type="text"
                placeholder="Definition"
                value={card.definition}
                onChange={e => updateCard(i, 'definition', e.target.value)}
              />
              <button className="del-btn" onClick={() => deleteCard(i)}>Delete</button>
            </div>
          </div>
        ))}
      </div>
      <div className="edit-actions">
        <button className="add-btn" onClick={addCard}>+ Add Card</button>
        <span className="card-count">
          {cards.length === 1 ? '1 card' : `${cards.length} cards`}
        </span>
      </div>
    </div>
  )
}
