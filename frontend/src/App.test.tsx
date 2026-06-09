import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import { App } from './App';

describe('App', () => {
  it('renders the Tralev workspace', () => {
    render(<App />);

    expect(screen.getByRole('heading', { name: 'TraLev' })).toBeInTheDocument();
    expect(screen.getByText('Trip Brief')).toBeInTheDocument();
    expect(screen.getByText('Structured Itinerary')).toBeInTheDocument();
  });
});
