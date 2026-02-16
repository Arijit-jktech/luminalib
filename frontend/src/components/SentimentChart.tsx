'use client';

import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Filler
} from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Filler);

export default function SentimentChart({ data }: { data: number[] }) {
  const chartData = {
    labels: data.map((_, i) => `Part ${i + 1}`),
    datasets: [{
      label: 'Emotional Tone',
      data: data,
      borderColor: 'rgb(59, 130, 246)',
      backgroundColor: 'rgba(59, 130, 246, 0.1)',
      fill: true,
      tension: 0.4, // Smoothing the line
    }]
  };

  const options = {
    responsive: true,
    scales: {
      y: { min: -1, max: 1 } // Fixed scale from Negative to Positive
    }
  };

  return <Line data={chartData} options={options} />;
}