import { cloneElement, useEffect, useId, useRef, useState } from 'react';
import { AlertCircle, ArrowLeft, ArrowRight, Inbox, Layers3, LoaderCircle, X } from 'lucide-react';

export function Brand() {
  return <div className="brand"><span className="brand-mark"><Layers3 size={21} /></span>Ledger<span className="brand-dot">.</span></div>;
}

export function useLoad(load, revision = 0) {
  const [result, setResult] = useState(null);
  useEffect(() => {
    let active = true;
    load().then(
      data => { if (active) setResult({ load, revision, data }); },
      error => {
        if (active) setResult(previous => ({
          load, revision, error, data: previous?.load === load ? previous.data : undefined,
        }));
      },
    );
    return () => { active = false; };
  }, [load, revision]);
  if (result?.load !== load) return { pending: true };
  return result.revision === revision ? result : { data: result.data, pending: true };
}

export function useAction() {
  const locked = useRef(false);
  const [state, setState] = useState({ busy: false, error: null });
  async function run(action) {
    if (locked.current) return;
    locked.current = true;
    setState({ busy: true, error: null });
    try {
      await action();
      setState({ busy: false, error: null });
    } catch (error) {
      setState({ busy: false, error });
    } finally {
      locked.current = false;
    }
  }
  return { ...state, run, clearError: () => setState({ busy: false, error: null }) };
}

export function submit(run, action) {
  return event => {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    run(() => action(values));
  };
}

export function Issue({ error, retry }) {
  if (!error) return null;
  return <div className="issue" role="alert">
    <AlertCircle size={17} aria-hidden="true" />
    <span>{error.message}</span>
    {retry && <button className="text-button" onClick={retry}>Retry</button>}
  </div>;
}

export function Loading({ label = 'Loading…' }) {
  return <div className="loading" role="status"><LoaderCircle size={18} className="spin" />{label}</div>;
}

export function Empty({ icon: Icon = Inbox, title, children, action }) {
  return <div className="empty">
    <span className="icon-tile muted"><Icon size={21} /></span>
    <strong>{title}</strong>
    {children && <p>{children}</p>}
    {action}
  </div>;
}

export function Dialog({ title, description, close, busy = false, children }) {
  const ref = useRef(null);
  useEffect(() => {
    const dialog = ref.current;
    dialog.showModal();
    return () => dialog.close();
  }, []);
  return <dialog ref={ref} aria-labelledby="dialog-title" className="dialog" onCancel={event => {
    event.preventDefault();
    if (!busy) close();
  }}>
    <header className="dialog-header">
      <div><h2 id="dialog-title">{title}</h2>{description && <p>{description}</p>}</div>
      <button type="button" className="icon-button" aria-label="Close dialog" disabled={busy} onClick={close}><X size={20} /></button>
    </header>
    {children}
  </dialog>;
}

export function Field({ label, hint, children }) {
  const id = useId();
  return <div className="field">
    <label htmlFor={id}>{label}</label>
    {cloneElement(children, { id, 'aria-describedby': hint ? `${id}-hint` : undefined })}
    {hint && <small id={`${id}-hint`}>{hint}</small>}
  </div>;
}

export function SubmitButton({ busy, children, className = 'primary' }) {
  return <button className={`button ${className}`} type="submit" disabled={busy}>
    {busy && <LoaderCircle size={17} className="spin" aria-hidden="true" />}{children}
  </button>;
}

export function Pages({ page, result, change }) {
  if (!result?.previous && !result?.next) return null;
  return <nav className="pagination" aria-label="Pagination">
    <button className="button secondary" disabled={!result.previous} onClick={() => change(page - 1)}><ArrowLeft size={16} /> Previous</button>
    <span>Page {page}</span>
    <button className="button secondary" disabled={!result.next} onClick={() => change(page + 1)}>Next <ArrowRight size={16} /></button>
  </nav>;
}
