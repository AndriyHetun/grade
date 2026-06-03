interface LogoProps {
  size?: number
  withText?: boolean
}

/**
 * KADRY emblem — гербовий щит з монограмою "К" та шевронами,
 * у мундирно-золотій гамі (не зірка).
 */
export default function Logo({ size = 40, withText = false }: LogoProps) {
  return (
    <div className="flex items-center gap-3">
      <svg
        width={size}
        height={size}
        viewBox="0 0 80 80"
        xmlns="http://www.w3.org/2000/svg"
        aria-label="KADRY"
      >
        <defs>
          <linearGradient id="kadry-shield-bg" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%"  stopColor="#3d3a2a" />
            <stop offset="100%" stopColor="#1e1c12" />
          </linearGradient>
          <linearGradient id="kadry-shield-gold" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%"  stopColor="#F5C447" />
            <stop offset="55%" stopColor="#F39200" />
            <stop offset="100%" stopColor="#A66B0A" />
          </linearGradient>
        </defs>

        {/* outer shield */}
        <path
          d="M40 4 L72 14 V36 C72 55 58 70 40 76 C22 70 8 55 8 36 V14 Z"
          fill="url(#kadry-shield-bg)"
          stroke="url(#kadry-shield-gold)"
          strokeWidth="2.5"
        />

        {/* inner golden frame */}
        <path
          d="M40 12 L64 21 V36 C64 51 53 63 40 68 C27 63 16 51 16 36 V21 Z"
          fill="none"
          stroke="url(#kadry-shield-gold)"
          strokeWidth="1.5"
          opacity="0.65"
        />

        {/* horizontal divider */}
        <line x1="18" y1="52" x2="62" y2="52" stroke="url(#kadry-shield-gold)"
              strokeWidth="1.2" opacity="0.6" />

        {/* monogram K */}
        <text
          x="40"
          y="46"
          fontFamily="'Times New Roman', Georgia, serif"
          fontWeight="700"
          fontSize="32"
          textAnchor="middle"
          fill="url(#kadry-shield-gold)"
        >
          К
        </text>

        {/* lower chevron */}
        <path d="M24 62 L40 56 L56 62"
              fill="none"
              stroke="url(#kadry-shield-gold)"
              strokeWidth="2"
              strokeLinejoin="round"
              strokeLinecap="round"
              opacity="0.85" />
      </svg>
      {withText && (
        <div>
          <div className="text-xl font-bold tracking-wider text-textp">KADRY</div>
          <div className="text-xs text-textm">Облік кадрів ВІТІ</div>
        </div>
      )}
    </div>
  )
}
