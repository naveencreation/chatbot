import React from 'react';
import { render, screen } from '@testing-library/react';
import ChatMessage from '../ChatMessage';

describe('ChatMessage', () => {
  it('renders a user message correctly', async () => {
    const msg = { role: 'user', content: 'Hello AI' };
    render(<ChatMessage message={msg} />);
    // message content is loaded lazily, wait for it
    expect(await screen.findByText('Hello AI')).toBeInTheDocument();
  });

  it('renders an assistant message with sources', async () => {
    const msg = {
      role: 'assistant',
      content: 'Here is the data.',
      sources: [{ document_name: 'test.pdf', chunk_index: 2, score: 0.95 }],
    };
    render(<ChatMessage message={msg} />);
    expect(await screen.findByText('Here is the data.')).toBeInTheDocument();
    expect(screen.getByText(/test\.pdf/)).toBeInTheDocument();
    expect(screen.getByText(/chunk 2/)).toBeInTheDocument();
  });

  it('renders typing indicator when isTyping is true', () => {
    const { container } = render(<ChatMessage isTyping={true} />);
    // The typing indicator has 3 bouncing spans
    const dots = container.querySelectorAll('span.bg-brand-600');
    expect(dots.length).toBe(3);
  });
});
