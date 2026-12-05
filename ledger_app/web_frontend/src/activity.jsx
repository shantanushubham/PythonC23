import { useState } from 'react';
import { ArrowDownLeft, ArrowUpRight, ChevronRight, Landmark, ReceiptText, Sparkles } from 'lucide-react';
import { api } from './api.js';
import { bankLabel, date, entryInfo, money, titleCase } from './ledger.js';
import { Dialog, Empty, Field, Issue, Loading, SubmitButton, submit, useAction, useLoad } from './ui.jsx';

const getBankEntry = async id => {
  try { return await api(`bank-transactions/${id}/`); }
  catch (error) { if (error.status !== 404) throw error; return null; }
};

const entryIcons = { sent: ArrowUpRight, received: ArrowDownLeft, deposit: ArrowDownLeft, withdrawal: ArrowUpRight, cashback: Sparkles };
const sign = incoming => incoming ? '+' : '−';

export function ActivityList({ rows, wallet, banks, open, onEmpty }) {
  if (!rows.length) return <Empty icon={ReceiptText} title="Nothing here yet" action={onEmpty}>
    Your transfers and cashback rewards will appear here.
  </Empty>;
  return <ul className="activity-list">
    {rows.map(row => {
      const { kind, label, subtitle, incoming } = entryInfo(row, wallet.id);
      const Icon = entryIcons[kind];
      const bank = banks.find(bank => bank.id === row.bank_account);
      const status = row.status ?? row.bank_status;
      const unsettled = status && status !== 'completed';
      return <li key={row.txn_id}><button className="activity-row" onClick={() => open(row.txn_id)}>
        <span className={`icon-tile ${kind}`}><Icon size={19} aria-hidden="true" /></span>
        <span className="activity-name"><strong>{label}</strong><small>{bank ? bankLabel(bank) : subtitle}{unsettled ? ` · ${titleCase(status)}` : ''}</small></span>
        <time dateTime={row.created_at}>{date(row.created_at)}</time>
        <span className={`activity-amount ${incoming && !unsettled ? 'credit' : ''}`}>{unsettled ? '' : sign(incoming)}{money(row.amount)}</span>
        <ChevronRight className="row-chevron" size={16} aria-hidden="true" />
      </button></li>;
    })}
  </ul>;
}

export function EntryDialog({ id, wallet, banks, close, changed }) {
  const [load] = useState(() => async () => {
    const entry = await api(`transactions/${id}/`);
    const info = entryInfo(entry, wallet.id);
    const bankEntry = ['deposit', 'withdrawal'].includes(info.kind) ? await getBankEntry(id) : null;
    return { entry, info, bankEntry };
  });
  const [revision, setRevision] = useState(0);
  const result = useLoad(load, revision);
  const action = useAction();
  const details = result.data;
  const bank = banks.find(bank => bank.id === details?.bankEntry?.bank_account);

  return <Dialog title="Transaction details" close={close} busy={action.busy}>
    {result.pending && <Loading label="Loading transaction…" />}
    <Issue error={result.error} retry={() => setRevision(n => n + 1)} />
    {details && (() => {
      const { entry, info, bankEntry } = details;
      const Icon = entryIcons[info.kind];
      return <>
        <div className="entry-summary">
          <span className={`icon-tile ${info.kind}`}><Icon size={22} /></span>
          <span>{info.label}</span>
          <strong>{bankEntry && bankEntry.status !== 'completed' ? '' : sign(info.incoming)}{money(entry.amount)}</strong>
        </div>
        <dl className="details">
          <div><dt>Date</dt><dd>{date(entry.created_at, true)}</dd></div>
          <div><dt>{bank ? 'Bank account' : 'Direction'}</dt><dd>{bank ? bankLabel(bank) : info.subtitle}</dd></div>
          {['deposit', 'withdrawal'].includes(info.kind) && <div><dt>Status</dt><dd><span className="badge"><Landmark size={13} />{titleCase(bankEntry?.status) || 'Not available'}</span></dd></div>}
          <div><dt>Reference</dt><dd className="reference">{entry.txn_id}</dd></div>
          {info.kind !== 'sent' && <div><dt>Note</dt><dd>{entry.remarks || '—'}</dd></div>}
        </dl>
        {info.kind === 'sent' && <form className="form" onSubmit={submit(action.run, async ({ remarks }) => {
          await api(`transactions/${id}/`, { method: 'PATCH', body: { remarks } });
          changed('Transaction note saved.');
          setRevision(n => n + 1);
        })}>
          <Issue error={action.error} />
          <Field label="Note"><textarea name="remarks" rows={2} defaultValue={entry.remarks ?? ''} /></Field>
          <div className="form-actions"><SubmitButton busy={action.busy}>Save note</SubmitButton></div>
        </form>}
      </>;
    })()}
  </Dialog>;
}
