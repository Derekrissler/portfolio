import { useState } from 'react'
import EditMode from './components/EditMode'
import StudyMode from './components/StudyMode'
import type { Card } from './types'

type Mode = 'edit' | 'study'

export default function App() {
  const [mode, setMode] = useState<Mode>('edit')
  const [cards, setCards] = useState<Card[]>([{ term: '', definition: '' }])

  return (
    <>
      <div className="banner">
        <h1>Dereks Custom Flashcards</h1>
        <button
          className={`mode-btn${mode === 'edit' ? ' active' : ''}`}
          onClick={() => setMode('edit')}
        >
          Edit Mode
        </button>
        <button
          className={`mode-btn${mode === 'study' ? ' active' : ''}`}
          onClick={() => setMode('study')}
        >
          Study Mode
        </button>
      </div>
      {mode === 'edit' ? (
        <EditMode cards={cards} onUpdate={setCards} />
      ) : (
        <StudyMode cards={cards} />
      )}
    </>
  )
}
