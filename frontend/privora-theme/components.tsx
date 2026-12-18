/** Optional React primitives; no API mocks, auth logic, or dependencies beyond React.
 * Place in the actual Next.js source layout and import theme.css at the root.
 */
import type { ButtonHTMLAttributes, HTMLAttributes, ReactNode } from 'react';

type Tone = 'red' | 'blue' | 'yellow' | 'green' | 'purple' | 'orange';
type Status = 'success' | 'danger' | 'info' | 'warning' | 'purple' | 'neutral';
const cx = (...parts: (string | undefined | false)[]) => parts.filter(Boolean).join(' ');
export function Panel({ title, actions, children, className, ...rest }: Omit<HTMLAttributes<HTMLElement>, 'title'> & { title?: ReactNode; actions?: ReactNode }) {
  return <section className={cx('pv-panel', className)} {...rest}>
    {(title || actions) && <header className="pv-panel-head"><h2 className="pv-panel-title">{title}</h2>{actions}</header>}
    {children}
  </section>;
}
export function Metric({ label, value, note, icon, tone = 'blue' }: { label: string; value: ReactNode; note?: ReactNode; icon: ReactNode; tone?: Tone }) {
  return <article className="pv-metric"><span className={`pv-icon-tile pv-tone-${tone}`} aria-hidden="true">{icon}</span><div><div className="pv-metric-label">{label}</div><div className="pv-metric-value">{value ?? '—'}</div>{note && <div className="pv-metric-note">{note}</div>}</div></article>;
}
export function StatusBadge({ tone = 'neutral', children }: { tone?: Status; children: ReactNode }) {
  return <span className={cx('pv-badge', tone !== 'neutral' && `pv-badge-${tone}`)}>{children}</span>;
}
export function Button({ variant = 'default', className, type = 'button', ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: 'default' | 'primary' | 'danger' | 'icon' }) {
  return <button type={type} className={cx('pv-btn', variant !== 'default' && `pv-btn-${variant}`, className)} {...props}/>;
}
export function EmptyState({ children }: { children: ReactNode }) { return <div className="pv-empty" role="status">{children}</div>; }
export function Notice({ children, error = false }: { children: ReactNode; error?: boolean }) { return <div role={error ? 'alert' : 'status'} className={cx('pv-alert', error && 'pv-alert-error')}>{children}</div>; }
