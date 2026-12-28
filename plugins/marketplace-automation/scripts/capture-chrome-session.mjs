/** One-time local session handoff. Never print the returned cookie payload. */
import {mkdir, writeFile, readFile, rename, rmdir} from 'node:fs/promises';
import {join} from 'node:path';
import {homedir} from 'node:os';
import {createHash, randomUUID} from 'node:crypto';

export async function captureChromeSession({tab, root=join(homedir(),'.codex','marketplace-seller-session')}) {
  await mkdir(root,{recursive:true});
  const lock=join(root,'operation.lock');
  await mkdir(lock);
  try {
  // The caller selects an existing Facebook tab in the user's connected Chrome.
  const cdp = await tab.capabilities.get('cdp');
  const payload = await cdp.send('Network.getCookies', {urls:['https://www.facebook.com/']});
  const source = payload.cookies || [];
  const account = source.find(c => c.name === 'c_user');
  if (!account || !source.some(c => c.name === 'xs')) throw new Error('Current Chrome is not signed in to Facebook.');
  const accountHash = createHash('sha256').update(account.value).digest('hex');
  // Shared atomic directory lock prevents concurrent capture/search operations.
  const markerPath = join(root,'session-account.json');
  let previous;
  try {previous=JSON.parse(await readFile(markerPath,'utf8'));}
  catch(e) {if(e.code!=='ENOENT') throw e;}
  if(previous && previous.account_hash!==accountHash) throw new Error('Account changed; inspect state before replacing the session.');
  const cookies = source.filter(c => /(^|\.)facebook\.com$/.test(c.domain)).map(c => ({
    name:c.name,value:c.value,domain:c.domain,path:c.path,expires:c.expires > 0 ? c.expires : -1,
    httpOnly:!!c.httpOnly,secure:!!c.secure,
    sameSite:['Strict','Lax','None'].includes(c.sameSite)?c.sameSite:'Lax'
  }));
  const temp=join(root,'chrome-session.'+randomUUID()+'.tmp');
  await writeFile(join(root,'.gitignore'),'*\n');
  await writeFile(temp,JSON.stringify({cookies,origins:[]}),{mode:0o600});
  await rename(temp,join(root,'chrome-session.json'));
  await writeFile(markerPath,JSON.stringify({account_hash:accountHash,captured_at:new Date().toISOString()}),{mode:0o600});
  return {ok:true,status:'session_captured',cookie_count:cookies.length};
  } finally { await rmdir(lock); }
}
