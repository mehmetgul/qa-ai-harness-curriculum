import { BookOpen, FlaskConical, HelpCircle, Trophy } from 'lucide-react';

// Visual identity for each task type: read / lab / quiz / capstone.
export const TASK_META = {
  read: { label: 'Read', verb: 'Read', Icon: BookOpen, color: 'text-sky-400', soft: 'bg-sky-500/12 text-sky-300 ring-sky-500/20' },
  lab: { label: 'Lab', verb: 'Build', Icon: FlaskConical, color: 'text-emerald-400', soft: 'bg-emerald-500/12 text-emerald-300 ring-emerald-500/20' },
  quiz: { label: 'Quiz', verb: 'Check', Icon: HelpCircle, color: 'text-amber-400', soft: 'bg-amber-500/12 text-amber-300 ring-amber-500/20' },
  capstone: { label: 'Capstone', verb: 'Ship', Icon: Trophy, color: 'text-orange-400', soft: 'bg-orange-500/12 text-orange-300 ring-orange-500/20' },
};

export default function TaskIcon({ type, size = 16 }) {
  const meta = TASK_META[type] || TASK_META.read;
  const { Icon } = meta;
  return <Icon size={size} className={meta.color} />;
}
