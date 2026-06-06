import { useState, useEffect, useCallback } from 'react'
import Flashcard from './Flashcard'
import type { Card } from '../types'

interface Props {
  cards: Card[]
}

function buildDeck(cards: Card[]): Card[] {
  return cards
    .filter(c => c.term || c.definition)
    .map(c => ({
      term: c.term || '(no term)',
      definition: c.definition || '(no definition)',
    }))
}

function shuffle<T>(arr: T[]): T[] {
  const copy = [...arr]
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[copy[i], copy[j]] = [copy[j], copy[i]]
  }
  return copy
}

export default function StudyMode({ cards }: Props) {
  const [deck, setDeck] = useState<Card[]>(() => buildDeck(cards))
  const [index, setIndex] = useState(0)
  const [isFlipped, setIsFlipped] = useState(false)

  useEffect(() => {
    setDeck(buildDeck(cards))
    setIndex(0)
    setIsFlipped(false)
  }, [cards])

  const goTo = useCallback((newIndex: number) => {
    setIndex(newIndex)
    setIsFlipped(false)
  }, [])

  useEffect(() => {
    function handleKey(e: KeyboardEvent) {
      if (deck.length === 0) return
      if (e.key === 'ArrowLeft' && index > 0) goTo(index - 1)
      if (e.key === 'ArrowRight' && index < deck.length - 1) goTo(index + 1)
      if (e.key === ' ' || e.key === 'Enter') {
        e.preventDefault()
        setIsFlipped(f => !f)
      }
    }
    window.addEventListener('keydown', handleKey)
    return () => window.removeEventListener('keydown', handleKey)
  }, [deck.length, index, goTo])

  if (deck.length === 0) {
    return (
      <div id="studyMode">
        <div className="empty-state">No cards yet — add some in Edit Mode!</div>
      </div>
    )
  }

  const progress = ((index + 1) / deck.length) * 100

  return (
    <div id="studyMode">
      <div className="study-header">Card {index + 1} of {deck.length}</div>
      <div className="progress-bar-wrap">
        <div id="progressBar" style={{ width: `${progress}%` }} />
      </div>
      <Flashcard
        term={deck[index].term}
        definition={deck[index].definition}
        isFlipped={isFlipped}
        onClick={() => setIsFlipped(f => !f)}
      />
      <div className="nav-row">
        <button className="nav-btn" onClick={() => goTo(index - 1)} disabled={index === 0}>
          ← Prev
        </button>
        <span className="card-counter">{index + 1} / {deck.length}</span>
        <button className="nav-btn" onClick={() => goTo(index + 1)} disabled={index === deck.length - 1}>
          Next →
        </button>
      </div>
      <div className="study-controls">
        <button className="ctrl-btn" onClick={() => { setDeck(d => shuffle(d)); goTo(0) }}>
          Shuffle
        </button>
        <button className="ctrl-btn" onClick={() => goTo(0)}>
          Restart
        </button>
      </div>
    </div>
  )
}
