import { useState } from 'react';
import { ArrowDownLeft, ArrowRight, ArrowUpRight, CircleCheck, Landmark, Layers3, LockKeyhole, Plus, Wallet } from 'lucide-react';
import { api, authenticate, forgetSession } from './api.js';
import { amountPattern, bankLabel, money, validAmount } from './ledger.js';
import { Brand, Dialog, Empty, Field, Issue, SubmitButton, submit, useAction } from './ui.jsx';

const modes = {
  send: { title: 'Send money', label: 'Send money', description: 'Move money directly to another Ledger wallet.', Icon: ArrowUpRight },
  deposit: { title: 'Add money', label: 'Add to wallet', description: 'Fund your wallet from a linked bank account.', Icon: ArrowDownLeft },
  withdrawal: { title: 'Withdraw money', label: 'Withdraw funds', description: 'Move money from your wallet to a linked bank account.', Icon: Landmark },
};

export function Auth() {
  const [signup, setSignup] = useState(false);
  const action = useAction();
  const changeMode = () => { action.clearError(); setSignup(value => !value); };
  return <main className="auth-layout">
    <aside className="auth-side">
      <Brand />
      <div className="auth-intro">
        <span className="eyebrow"><span className="pulse-dot" /> THE PERSONAL WALLET</span>
        <h1>Make your money<br />feel at home.</h1>
        <p>Send, receive, and keep track of every rupee, all in one place.</p>
        <div className="auth-illustration" aria-hidden="true">
          <div className="mini-wallet"><Layers3 size={30} /><span>LEDGER WALLET</span><strong>₹</strong></div>
          <span className="orbit-icon"><ArrowUpRight size={24} /></span>
          <span className="orbit-icon second"><CircleCheck size={23} /></span>
        </div>
      </div>
      <p className="auth-footer"><LockKeyhole size={15} /> A dedicated workspace for your wallet</p>
    </aside>
    <section className="auth-main">
      <div className="auth-card">
        <div className="mobile-brand"><Brand /></div>
        <span className="icon-tile muted"><Wallet size={23} /></span>
        <h2>{signup ? 'Create your account' : 'Welcome back'}</h2>
        <p>{signup ? 'Your Ledger wallet will be ready as soon as you sign up.' : 'Sign in to manage your Ledger wallet.'}</p>
        <form className="form" key={String(signup)} onSubmit={submit(action.run, async values => {
          if (signup && values.password !== values.confirm_password) throw new Error('Passwords do not match.');
          await authenticate(signup ? 'signup' : 'login', values);
        })}>
          <Issue error={action.error} />
          {signup && <div className="field-pair">
            <Field label="First name"><input name="first_name" autoComplete="given-name" maxLength={150} /></Field>
            <Field label="Last name"><input name="last_name" autoComplete="family-name" maxLength={150} /></Field>
          </div>}
          <Field label="Email address"><input name="email" type="email" autoComplete="username" placeholder="you@example.com" required /></Field>
          <Field label="Password"><input name="password" type="password" autoComplete={signup ? 'new-password' : 'current-password'} placeholder="Enter your password" minLength={signup ? 8 : undefined} required /></Field>
          {signup && <Field label="Confirm password"><input name="confirm_password" type="password" autoComplete="new-password" placeholder="Re-enter your password" required /></Field>}
          <SubmitButton busy={action.busy}>{signup ? 'Create account' : 'Sign in'} <ArrowRight size={17} /></SubmitButton>
        </form>
        <div className="auth-toggle">{signup ? 'Already have an account?' : 'New to Ledger?'} <button className="text-button" disabled={action.busy} onClick={changeMode}>{signup ? 'Sign in' : 'Create an account'}</button></div>
      </div>
    </section>
  </main>;
}

export function TransferDialog({ mode, wallet, banks, close, open, changed }) {
  const action = useAction();
  const { title, label, description, Icon } = modes[mode];
  const sending = mode === 'send';
  return <Dialog title={title} description={description} close={close} busy={action.busy}>
    {!sending && !banks.length ? <Empty icon={Landmark} title="Link a bank account first" action={<button className="button primary" onClick={() => open({ type: 'bank' })}><Plus size={17} /> Link bank account</button>}>
      You’ll need a bank account before you can move money between your bank and wallet.
    </Empty> : <form className="form" onSubmit={submit(action.run, async ({ amount, remarks, receiver_wallet, bank_account }) => {
      if (!validAmount(amount)) throw new Error('Enter an amount greater than zero with up to two decimal places.');
      if (sending && BigInt(receiver_wallet) === BigInt(wallet.id)) throw new Error('Enter a wallet ID other than your own.');
      await api('transactions/', {
        method: 'POST',
        body: sending ? { amount, remarks, sender_wallet: wallet.id, receiver_wallet, transaction_type: 'WALLET' }
          : {
              amount, remarks, bank_account, transaction_type: 'BANK',
              sender_wallet: mode === 'withdrawal' ? wallet.id : null,
              receiver_wallet: mode === 'deposit' ? wallet.id : null,
            },
      });
      close();
      changed(mode === 'send' ? 'Money sent.' : mode === 'deposit' ? 'Money added to your wallet.' : 'Withdrawal recorded.');
    })}>
      <Issue error={action.error} />
      {sending
        ? <Field label="Recipient wallet ID" hint="Ask the recipient for the wallet ID shown on their Overview."><input name="receiver_wallet" inputMode="numeric" pattern="[1-9][0-9]{0,18}" placeholder="e.g. 1042" required /></Field>
        : <Field label="Bank account"><select name="bank_account" required defaultValue={banks[0].id}>
          {banks.map(bank => <option value={bank.id} key={bank.id}>{bankLabel(bank)}</option>)}
        </select></Field>}
      <Field label="Amount (INR)" hint={`Available in your wallet: ${money(wallet.balance)}`}><input name="amount" inputMode="decimal" pattern={amountPattern} placeholder="0.00" required /></Field>
      <Field label="Note (optional)"><textarea name="remarks" rows={2} placeholder="What’s it for?" /></Field>
      {!sending && <p className="form-hint">Bank movements are recorded in Ledger. No external bank is contacted.</p>}
      <div className="form-actions"><button type="button" className="button secondary" onClick={close} disabled={action.busy}>Cancel</button><SubmitButton busy={action.busy}><Icon size={17} />{label}</SubmitButton></div>
    </form>}
  </Dialog>;
}

export function BankDialog({ bank, close, changed }) {
  const action = useAction();
  return <Dialog title={bank ? 'Edit bank account' : 'Link a bank account'} description="Use an Indian bank account to record deposits and withdrawals." close={close} busy={action.busy}>
    <form className="form" onSubmit={submit(action.run, async body => {
      await api(bank ? `bank-accounts/${bank.id}/` : 'bank-accounts/', { method: bank ? 'PATCH' : 'POST', body });
      close();
      changed(bank ? 'Bank account updated.' : 'Bank account linked.');
    })}>
      <Issue error={action.error} />
      <Field label="Account holder name"><input name="account_holder_name" placeholder="Name on the account" defaultValue={bank?.account_holder_name} maxLength={150} required /></Field>
      <Field label="Bank name"><input name="bank_name" placeholder="e.g. HDFC Bank" defaultValue={bank?.bank_name} maxLength={150} required /></Field>
      <Field label="Account number"><input name="account_number" inputMode="numeric" pattern="[0-9]{9,18}" title="9 to 18 digits" defaultValue={bank?.account_number} required /></Field>
      <div className="field-pair">
        <Field label="IFSC code"><input name="ifsc_code" pattern="[A-Za-z]{4}0[A-Za-z0-9]{6}" maxLength={11} placeholder="HDFC0001234" defaultValue={bank?.ifsc_code} required /></Field>
        <Field label="Account type"><select name="account_type" defaultValue={bank?.account_type ?? 'savings'}><option value="savings">Savings</option><option value="current">Current</option></select></Field>
      </div>
      <div className="form-actions"><button type="button" className="button secondary" onClick={close} disabled={action.busy}>Cancel</button><SubmitButton busy={action.busy}>{bank ? 'Save changes' : 'Link bank account'}</SubmitButton></div>
    </form>
  </Dialog>;
}

export function DeleteDialog({ bank, user, close, changed }) {
  const action = useAction();
  const title = bank ? 'Remove bank account?' : 'Deactivate your account?';
  const description = bank
    ? `Remove ${bankLabel(bank)} from Ledger? Accounts with transaction history cannot be removed.`
    : 'You’ll be signed out and won’t be able to sign in again. Your transaction history will be retained.';
  return <Dialog title={title} description={description} close={close} busy={action.busy}>
    <form className="form" onSubmit={submit(action.run, async () => {
      await api(bank ? `bank-accounts/${bank.id}/` : `users/${user.id}/`, { method: 'DELETE' });
      close();
      if (bank) changed('Bank account removed.');
      else forgetSession();
    })}>
      <Issue error={action.error} />
      <div className="form-actions"><button type="button" className="button secondary" onClick={close} disabled={action.busy} autoFocus>Cancel</button>
        <SubmitButton busy={action.busy} className="danger">{bank ? 'Remove bank account' : 'Deactivate account'}</SubmitButton>
      </div>
    </form>
  </Dialog>;
}
