import type { ReactNode } from 'react';
import type { Metadata } from 'next';
import { RootProvider } from 'fumadocs-ui/provider';
import { Inter } from 'next/font/google';
import './globals.css';

const inter = Inter({
  subsets: ['latin'],
  weight: ['300', '400', '500', '600', '700'],
  variable: '--font-inter',
});

export const metadata: Metadata = {
  metadataBase: new URL('https://docs.smartify.in'),
  title: {
    default: 'Smartify Docs — Smart Home Automation Documentation',
    template: '%s | Smartify Docs',
  },
  description:
    'Technical documentation, product specs, installation guides, and integration references for Smartify smart home automation products.',
  keywords: [
    'Smartify',
    'smart home',
    'home automation',
    'Zigbee',
    'smart switch',
    'TAC',
    'TOQ',
    'retrofit relay',
    'home assistant',
    'India',
  ],
  authors: [{ name: 'Smartify', url: 'https://smartify.in' }],
  creator: 'Smartify',
  publisher: 'Smartify',
  icons: {
    icon: [
      { url: '/favicon.ico', sizes: '48x48' },
      { url: '/favicon.png', type: 'image/png', sizes: '512x512' },
    ],
    apple: { url: '/apple-touch-icon.png', sizes: '180x180' },
  },
  openGraph: {
    type: 'website',
    locale: 'en_IN',
    url: 'https://docs.smartify.in',
    siteName: 'Smartify Docs',
    title: 'Smartify Docs — Smart Home Automation Documentation',
    description:
      'Technical documentation, product specs, and installation guides for Smartify smart home automation products.',
    images: [
      {
        url: '/og-image.png',
        width: 1200,
        height: 630,
        alt: 'Smartify Docs',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Smartify Docs',
    description: 'Technical documentation for Smartify smart home automation.',
    images: ['/og-image.png'],
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-video-preview': -1,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
  alternates: {
    canonical: 'https://docs.smartify.in',
  },
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
      </head>
      <body className={inter.variable}>
        <RootProvider theme={{ defaultTheme: 'light', disableTransitionOnChange: true }}>{children}</RootProvider>
      </body>
    </html>
  );
}
