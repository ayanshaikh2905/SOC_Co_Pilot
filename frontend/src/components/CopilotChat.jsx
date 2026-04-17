import { useState, useRef, useEffect } from 'react'

/**
 * Lightweight markdown renderer for LLM chat responses.
 * Handles: **bold**, *italic*, numbered lists, bullet lists, line breaks.
 */
function renderMarkdown(text) {
    if (!text) return null

    // Split into lines for list handling
    const lines = text.split('\n')
    const elements = []
    let buffer = []

    const flushBuffer = (key) => {
        if (buffer === '' || (Array.isArray(buffer) && buffer.length === 0)) return
        elements.push(
            <p key={`p-${key}`} style={{ margin: '0 0 6px 0' }}>
                {buffer}
            </p>
        )
        buffer = []
    }

    const parseInline = (str) => {
        // Replace **bold** and *italic* with React elements
        const parts = []
        const regex = /\*\*(.+?)\*\*|\*(.+?)\*/g
        let last = 0
        let m
        while ((m = regex.exec(str)) !== null) {
            if (m.index > last) parts.push(str.slice(last, m.index))
            if (m[1] !== undefined) {
                parts.push(<strong key={m.index}>{m[1]}</strong>)
            } else if (m[2] !== undefined) {
                parts.push(<em key={m.index}>{m[2]}</em>)
            }
            last = regex.lastIndex
        }
        if (last < str.length) parts.push(str.slice(last))
        return parts.length === 1 && typeof parts[0] === 'string' ? parts[0] : parts
    }

    lines.forEach((line, i) => {
        const numbered = line.match(/^(\d+\.\s+)(.*)/)
        const bulleted = line.match(/^[-*]\s+(.*)/)

        if (numbered) {
            flushBuffer(i)
            elements.push(
                <div key={`li-${i}`} style={{ display: 'flex', gap: 6, marginBottom: 4 }}>
                    <span style={{ color: 'var(--accent)', fontWeight: 700, flexShrink: 0 }}>{numbered[1]}</span>
                    <span>{parseInline(numbered[2])}</span>
                </div>
            )
        } else if (bulleted) {
            flushBuffer(i)
            elements.push(
                <div key={`li-${i}`} style={{ display: 'flex', gap: 6, marginBottom: 4 }}>
                    <span style={{ color: 'var(--accent)', flexShrink: 0 }}>•</span>
                    <span>{parseInline(bulleted[1])}</span>
                </div>
            )
        } else if (line.trim() === '') {
            flushBuffer(i)
        } else {
            buffer = parseInline(line)
            flushBuffer(i)
        }
    })
    flushBuffer('end')
    return elements
}

export default function CopilotChat({ incidentId }) {
    const [messages, setMessages] = useState([
        { role: 'assistant', content: 'Hello analyst. I am analyzing Incident #' + incidentId + '. How can I help you investigate this?' }
    ])
    const [input, setInput] = useState('')
    const [isLoading, setIsLoading] = useState(false)
    const messagesEndRef = useRef(null)

    // Auto-scroll to bottom of chat
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }, [messages])

    const handleSubmit = async (e) => {
        e.preventDefault()
        if (!input.trim() || isLoading) return

        const userMessage = { role: 'user', content: input }
        setMessages(prev => [...prev, userMessage])
        setInput('')
        setIsLoading(true)

        try {
            // Create a temporary message for the assistant's streaming response
            setMessages(prev => [...prev, { role: 'assistant', content: '' }])

            const response = await fetch(`/incidents/${incidentId}/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ messages: [...messages, userMessage] })
            })

            if (!response.ok) throw new Error(`HTTP ${response.status}`)

            // Stream the response reader
            const reader = response.body.getReader()
            const decoder = new TextDecoder()
            let done = false

            while (!done) {
                const { value, done: doneReading } = await reader.read()
                done = doneReading
                const chunkValue = decoder.decode(value, { stream: true })

                // Append chunk to the last message (clone to avoid mutation)
                setMessages(prev => {
                    const newMessages = [...prev]
                    const lastIndex = newMessages.length - 1
                    newMessages[lastIndex] = {
                        ...newMessages[lastIndex],
                        content: newMessages[lastIndex].content + chunkValue
                    }
                    return newMessages
                })
            }
        } catch (err) {
            setMessages(prev => {
                const newMessages = [...prev]
                newMessages[newMessages.length - 1].content = `⚠ Error connecting to Copilot: ${err.message}`
                return newMessages
            })
        } finally {
            setIsLoading(false)
        }
    }

    return (
        <div className="chat-container animate-slide-up delay-500">
            <div className="chat-header">
                <span className="shield-icon" style={{ fontSize: '1.2rem' }}>🤖</span>
                <span className="chat-title">SOC Co-Pilot Chat</span>
            </div>

            <div className="chat-messages">
                {messages.map((m, i) => (
                    <div key={i} className={`chat-bubble-wrap ${m.role}`}>
                        <span className="chat-role-icon">{m.role === 'assistant' ? '🛡️' : '👤'}</span>
                        <div className={`chat-bubble ${m.role}`}>
                        <div className="chat-bubble-text">{renderMarkdown(m.content)}</div>
                        </div>
                    </div>
                ))}
                {isLoading && (
                    <div className="chat-bubble-wrap assistant">
                        <span className="chat-role-icon">🛡️</span>
                        <div className="chat-bubble assistant">
                            <div className="chat-loading-dots">
                                <span>.</span><span>.</span><span>.</span>
                            </div>
                        </div>
                    </div>
                )}
                <div ref={messagesEndRef} />
            </div>

            <form className="chat-input-wrap" onSubmit={handleSubmit}>
                <input
                    type="text"
                    className="chat-input"
                    value={input}
                    onChange={e => setInput(e.target.value)}
                    placeholder="Ask about IPs, context, or remediation..."
                    disabled={isLoading}
                />
                <button type="submit" className="chat-send-btn" disabled={isLoading || !input.trim()}>
                    {isLoading ? '...' : 'Send'}
                </button>
            </form>
        </div>
    )
}
