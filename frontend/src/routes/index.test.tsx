import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'

function Home() {
  return (
    <div className="p-8">
      <h1 className="text-4xl font-bold">Welcome to TanStack Start</h1>
      <p className="mt-4 text-lg">
        Edit <code>src/routes/index.tsx</code> to get started.
      </p>
    </div>
  )
}

describe('Home component', () => {
  it('renders the welcome heading', () => {
    render(<Home />)
    const heading = screen.getByText('Welcome to TanStack Start')
    expect(heading).toBeDefined()
    expect(heading.tagName).toBe('H1')
  })

  it('renders the edit instruction paragraph', () => {
    render(<Home />)
    const paragraph = screen.getByText(/Edit/)
    expect(paragraph).toBeDefined()
    expect(paragraph.tagName).toBe('P')
  })

  it('shows the file path in a code element', () => {
    render(<Home />)
    const code = screen.getByText('src/routes/index.tsx')
    expect(code).toBeDefined()
    expect(code.tagName).toBe('CODE')
  })

  it('applies correct CSS classes to heading', () => {
    render(<Home />)
    const heading = screen.getByText('Welcome to TanStack Start')
    expect(heading.className).toContain('text-4xl')
    expect(heading.className).toContain('font-bold')
  })

  it('wraps content in a div with padding', () => {
    render(<Home />)
    const heading = screen.getByText('Welcome to TanStack Start')
    const wrapper = heading.parentElement
    expect(wrapper).toBeDefined()
    expect(wrapper?.className).toContain('p-8')
  })

  it('paragraph has correct styling', () => {
    render(<Home />)
    const paragraph = screen.getByText(/Edit/)
    expect(paragraph.className).toContain('mt-4')
    expect(paragraph.className).toContain('text-lg')
  })
})
