import { StrictMode, useCallback, useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { createRoot } from 'react-dom/client';
import {
  ArrowDownLeft, ArrowRight, ArrowUpRight, BadgeIndianRupee, ChevronRight, CircleCheck,
  Copy, Landmark, LayoutGrid, LogOut, Plus, ReceiptText, Settings2, Sparkles, Wallet, X,
} from 'lucide-react';
import { api, getBanks, getSession, signOut, subscribeSession } from './api.js';
import { ActivityList, EntryDialog } from './activity.jsx';
import { Auth, BankDialog, DeleteDialog, TransferDialog } from './forms.jsx';
import { displayName, money, titleCase } from './ledger.js';
import {
  Brand, Empty, Field, Issue, Loading, Pages, SubmitButton, submit, useAction, useLoad,
} from './ui.jsx';
import './styles.css';

const routes = {
  overview: { label: 'Overview', Icon: LayoutGrid },
  activity: { label: 'Activity', Icon: ReceiptText },
  banks: { label: 'Bank accounts', Icon: Landmark },
  profile: { label: 'Settings', Icon: Settings2 },
};
const readRoute = () => {
  const hash = window.location.hash.slice(1);
  return Object.hasOwn(routes, hash) ? hash : 'overview';
};
const loadWorkspace = async () => {
  const [user, wallet, banks] = await Promise.all([api('users/me/'), api('wallets/me/'), getBanks()]);
  return { user, wallet, banks };
};
const latest = () => api('transactions/');

function PageTitle({ tag, title, children, action }) {
  return <div className="page-title"><div>
    <span className="eyebrow">{tag}</span><h1>{title}</h1><p>{children}</p>
  </div>{action}</div>;
}

function Overview({ user, wallet, banks, open, revision, tell }) {
  const [retry, setRetry] = useState(0);
  const result = useLoad(latest, `${revision}:${retry}`);
  return <div className="page">
    <PageTitle tag="YOUR WALLET AT A GLANCE" title="Overview">
      {user.first_name ? `Welcome, ${user.first_name}. ` : ''}Here’s what’s happening with your wallet.
    </PageTitle>
    <div className="overview-grid">
      <section className="balance-card" aria-label="Wallet balance">
        <div className="balance-top"><span className="balance-icon"><Wallet size={23} /></span><span className="balance-currency"><span /> INR</span></div>
        <div className="balance-content"><span>Available balance</span><strong>{money(wallet.balance)}</strong></div>
        <div className="balance-bottom"><span>Ledger wallet</span><span>Wallet #{wallet.id}</span></div>
      </section>
      <section className="panel quick-actions">
        <h2>Quick actions</h2>
        {[
          { type: 'send', title: 'Send money', subtitle: 'To another Ledger wallet', color: 'sent', Icon: ArrowUpRight },
          { type: 'deposit', title: 'Add money', subtitle: 'From a linked bank account', color: 'deposit', Icon: Plus },
          { type: 'withdrawal', title: 'Withdraw', subtitle: 'To a linked bank account', color: 'withdrawal', Icon: ArrowDownLeft },
        ].map(({ type, title, subtitle, Icon, color }) => <button key={type} className="quick-row" onClick={() => open({ type })}>
          <span className={`icon-tile ${color}`}><Icon size={20} /></span>
          <span><strong>{title}</strong><small>{subtitle}</small></span><ChevronRight size={17} className="row-chevron" />
        </button>)}
      </section>
      <section className="panel recent">
        <div className="panel-heading"><div><h2>Recent activity</h2><p>Your latest wallet movements.</p></div><a className="text-button" href="#activity">View all <ArrowRight size={16} /></a></div>
        <Issue error={result.error} retry={() => setRetry(n => n + 1)} />
        {result.pending && !result.data && <Loading label="Loading activity…" />}
        {result.data && <ActivityList rows={result.data.results.slice(0, 6)} wallet={wallet} banks={banks} open={id => open({ type: 'entry', id })}
          onEmpty={<button className="button secondary" onClick={() => open({ type: 'deposit' })}><Plus size={16} /> Add money</button>} />}
      </section>
      <div className="overview-aside">
        <section className="panel wallet-info">
          <div className="section-title"><span className="icon-tile muted"><Wallet size={19} /></span><div><h2>Your wallet ID</h2><p>Share this ID to receive money.</p></div></div>
          <div className="copy-box"><span>#{wallet.id}</span><button className="icon-button" aria-label="Copy wallet ID" onClick={async () => {
            try { await navigator.clipboard.writeText(String(wallet.id)); tell('Wallet ID copied.'); }
            catch { tell(`Could not copy. Your wallet ID is ${wallet.id}.`, true); }
          }}><Copy size={17} /></button></div>
        </section>
        <section className="reward-card">
          <span className="icon-tile cashback"><Sparkles size={20} /></span>
          <div><h2>Cashback rewards</h2><p>Wallet transfers of ₹20 or more have a 1% chance of earning up to ₹100 back.</p></div>
        </section>
      </div>
    </div>
  </div>;
}

function History({ endpoint, revision, open, wallet, banks }) {
  const [page, setPage] = useState(1);
  const [retry, setRetry] = useState(0);
  const load = useCallback(() => api(`${endpoint}/?page=${page}`), [endpoint, page]);
  const result = useLoad(load, `${revision}:${retry}`);
  return <>
    {result.pending && !result.data && <Loading label="Loading transactions…" />}
    <Issue error={result.error} retry={() => result.error.status === 404 && page !== 1 ? setPage(1) : setRetry(n => n + 1)} />
    {result.data && <>
      <ActivityList rows={result.data.results} wallet={wallet} banks={banks} open={id => open({ type: 'entry', id })} />
      <Pages page={page} result={result.data} change={setPage} />
    </>}
  </>;
}

function BankAccounts({ wallet, banks, open, revision }) {
  return <div className="page">
    <PageTitle tag="BANKING" title="Bank accounts" action={<button className="button primary" onClick={() => open({ type: 'bank' })}><Plus size={18} /> Link bank account</button>}>
      Manage linked accounts and view movements between your bank and wallet.
    </PageTitle>
    {banks.length ? <div className="bank-grid">{banks.map(bank => <section key={bank.id} className="panel bank-card">
      <div className="bank-card-top"><span className="icon-tile muted"><Landmark size={21} /></span><span className="badge">{titleCase(bank.account_type)}</span></div>
      <h2>{bank.bank_name}</h2><p>{bank.account_holder_name}</p><p className="account-number">•••• {bank.account_number.slice(-4)} <span>{bank.ifsc_code}</span></p>
      <div className="bank-card-actions">
        <button className="button secondary" onClick={() => open({ type: 'bank', bank })}>Edit</button>
        <button className="text-button destructive" onClick={() => open({ type: 'remove', bank })}>Remove</button>
      </div>
    </section>)}</div> : <section className="panel"><Empty icon={Landmark} title="No linked bank accounts">
      Link an account to record deposits to and withdrawals from your wallet.
    </Empty></section>}
    <section className="panel">
      <div className="panel-heading"><div><h2>Bank activity</h2><p>Deposits and withdrawals recorded in Ledger.</p></div></div>
      <History endpoint="bank-transactions" revision={revision} open={open} wallet={wallet} banks={banks} />
    </section>
  </div>;
}

function Profile({ user, changed, open }) {
  const profile = useAction();
  const password = useAction();
  return <div className="page settings">
    <PageTitle tag="YOUR ACCOUNT" title="Settings">Manage your profile and account access.</PageTitle>
    <section className="panel settings-panel"><h2>Personal details</h2><p>Update your name or sign-in email.</p>
      <form className="form" onSubmit={submit(profile.run, async body => {
        await api('users/me/', { method: 'PATCH', body });
        changed('Profile saved.');
      })}>
        <Issue error={profile.error} />
        <div className="field-pair">
          <Field label="First name"><input name="first_name" defaultValue={user.first_name} maxLength={150} autoComplete="given-name" /></Field>
          <Field label="Last name"><input name="last_name" defaultValue={user.last_name} maxLength={150} autoComplete="family-name" /></Field>
        </div>
        <Field label="Email address"><input name="email" type="email" defaultValue={user.email} autoComplete="username" required /></Field>
        <div className="form-actions"><SubmitButton busy={profile.busy}>Save profile</SubmitButton></div>
      </form>
    </section>
    <section className="panel settings-panel"><h2>Change password</h2><p>Choose a password with at least eight characters.</p>
      <form className="form" onSubmit={event => {
        const form = event.currentTarget;
        submit(password.run, async ({ old_password, new_password, confirm_password }) => {
          if (new_password !== confirm_password) throw new Error('New passwords do not match.');
          await api('auth/change-password/', { method: 'POST', body: { old_password, new_password } });
          form.reset();
          changed('Password updated.');
        })(event);
      }}>
        <Issue error={password.error} />
        <Field label="Current password"><input name="old_password" type="password" autoComplete="current-password" required /></Field>
        <div className="field-pair">
          <Field label="New password"><input name="new_password" type="password" autoComplete="new-password" minLength={8} required /></Field>
          <Field label="Confirm new password"><input name="confirm_password" type="password" autoComplete="new-password" required /></Field>
        </div>
        <div className="form-actions"><SubmitButton busy={password.busy}>Change password</SubmitButton></div>
      </form>
    </section>
    <section className="panel settings-panel danger-zone"><div><h2>Deactivate account</h2><p>Disable sign-in and keep your ledger records intact.</p></div>
      <button className="button secondary destructive" onClick={() => open({ type: 'deactivate' })}>Deactivate account</button>
    </section>
  </div>;
}

function Workspace() {
  const [route, setRoute] = useState(readRoute);
  const [revision, setRevision] = useState(0);
  const [modal, setModal] = useState(null);
  const [toast, setToast] = useState(null);
  const [signingOut, setSigningOut] = useState(false);
  const main = useRef(null);
  const result = useLoad(loadWorkspace, revision);
  const { user, wallet, banks } = result.data ?? {};
  const refresh = () => setRevision(n => n + 1);
  const tell = (message, error = false) => setToast({ message, error });
  const changed = message => { tell(message); refresh(); };
  const close = () => setModal(null);
  useEffect(() => {
    function navigate() { setRoute(readRoute()); setModal(null); window.scrollTo(0, 0); main.current?.focus(); }
    window.addEventListener('hashchange', navigate);
    return () => window.removeEventListener('hashchange', navigate);
  }, []);
  useEffect(() => {
    document.title = `${routes[route].label} · Ledger`;
    return () => { document.title = 'Ledger — Your digital wallet'; };
  }, [route]);
  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => setToast(null), 6000);
    return () => clearTimeout(timer);
  }, [toast]);

  return <div className="workspace">
    <a className="skip-link" href="#main" onClick={event => { event.preventDefault(); main.current?.focus(); }}>Skip to content</a>
    <aside className="sidebar">
      <a className="brand-link" href="#overview" aria-label="Ledger overview"><Brand /></a>
      <nav className="navigation" aria-label="Workspace">
        <span className="nav-label">WORKSPACE</span>
        {Object.entries(routes).map(([id, { label, Icon }]) => <a key={id} href={`#${id}`} aria-current={route === id ? 'page' : undefined}>
          <Icon size={19} aria-hidden="true" /><span>{label}</span>
        </a>)}
      </nav>
      <div className="sidebar-footer">
        {user && <div className="user-chip"><span className="avatar">{(user.first_name || user.email)[0].toUpperCase()}{user.last_name?.[0]?.toUpperCase()}</span>
          <div><strong>{displayName(user)}</strong><small>{user.email}</small></div>
        </div>}
        <button className="sign-out" disabled={signingOut} onClick={async () => {
          setSigningOut(true);
          try { await signOut(); } catch { /* Local sign-out still completes. */ }
        }}><LogOut size={18} /> <span>Sign out</span></button>
      </div>
    </aside>
    <div className="main-shell">
      <header className="topbar"><div className="breadcrumb"><span>Workspace</span><ChevronRight size={14} /><strong>{routes[route].label}</strong></div><span className="top-currency"><BadgeIndianRupee size={16} /> INR wallet</span></header>
      <main className="page-container" ref={main} id="main" tabIndex={-1}>
        <Issue error={result.error} retry={refresh} />
        {result.pending && !user && <Loading label="Loading your wallet…" />}
        {user && route === 'overview' && <Overview {...{ user, wallet, banks, revision, tell }} open={setModal} />}
        {user && route === 'activity' && <div className="page">
          <PageTitle tag="WALLET HISTORY" title="Activity">Review transfers, bank movements, and cashback rewards.</PageTitle>
          <section className="panel"><div className="panel-heading"><div><h2>All transactions</h2><p>Newest transactions first.</p></div></div>
            <History endpoint="transactions" {...{ wallet, banks, revision }} open={setModal} />
          </section>
        </div>}
        {user && route === 'banks' && <BankAccounts {...{ wallet, banks, revision }} open={setModal} />}
        {user && route === 'profile' && <Profile {...{ user, changed }} open={setModal} />}
      </main>
    </div>
    {toast && <div className={`toast${toast.error ? ' toast-error' : ''}`} role={toast.error ? 'alert' : 'status'}>
      {!toast.error && <CircleCheck size={19} />}{toast.message}<button className="icon-button" aria-label="Dismiss message" onClick={() => setToast(null)}><X size={17} /></button>
    </div>}
    {modal && user && (() => {
      const { type, bank, id } = modal;
      if (type === 'entry') return <EntryDialog key={id} {...{ id, wallet, banks, close, changed }} />;
      if (type === 'bank') return <BankDialog key={bank?.id ?? 'new'} {...{ bank, close, changed }} />;
      if (type === 'remove' || type === 'deactivate') return <DeleteDialog {...{ bank, user, close, changed }} />;
      return <TransferDialog key={type} mode={type} {...{ wallet, banks, close, changed }} open={setModal} />;
    })()}
  </div>;
}

function App() {
  const session = useSyncExternalStore(subscribeSession, getSession);
  return session ? <Workspace /> : <Auth />;
}

createRoot(document.getElementById('root')).render(<StrictMode><App /></StrictMode>);
