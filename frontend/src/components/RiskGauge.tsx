interface Props {
  score: number;  // 0-1
  label: string;
}

export default function RiskGauge({ score, label }: Props) {
  const percentage = Math.round(score * 100);
  const color =
    score < 0.3 ? '#16a34a' :
    score < 0.6 ? '#d97706' :
    '#dc2626';

  // SVG semicircle gauge
  const radius = 60;
  const circumference = Math.PI * radius;
  const offset = circumference - (score * circumference);

  return (
    <div className="flex flex-col items-center">
      <svg width="140" height="80" viewBox="0 0 140 80">
        {/* Background arc */}
        <path
          d="M 10 75 A 60 60 0 0 1 130 75"
          fill="none"
          stroke="#e2e8f0"
          strokeWidth="10"
          strokeLinecap="round"
        />
        {/* Value arc */}
        <path
          d="M 10 75 A 60 60 0 0 1 130 75"
          fill="none"
          stroke={color}
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={`${circumference}`}
          strokeDashoffset={offset}
          style={{ transition: 'stroke-dashoffset 0.5s ease' }}
        />
        <text x="70" y="65" textAnchor="middle" className="text-2xl font-bold" fill={color} fontSize="24">
          {percentage}%
        </text>
      </svg>
      <p className="text-xs text-slate-500 mt-1">{label}</p>
    </div>
  );
}
