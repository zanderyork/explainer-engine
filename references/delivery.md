# Delivery: Google Drive

Every finished reel is uploaded to the owner's Google Drive so it can be posted from a phone at full quality. This is the last step of every reel, not an extra.

Which account and which folder: read `private/drive.md` (local only, git-ignored). If it is missing, ask the owner for the account and create the root folder "Explainer Engine" with them. Never upload to any other account, and check the signed-in account on the Drive page before sending anything.

## Layout in Drive

```
Explainer Engine/
  01 - How a text message travels/
    text-message.mp4            full quality, exactly the file in renders/
    text-message-cover.png
    text-message-caption.txt    the post text
  02 - Tap to pay/
  NN - <Title>/
```

Number folders in the order the reels were made. Use the reel's plain title, not its slug.

## Steps

1. Stage the files: `node scripts/drive-stage.mjs <slug>`. It copies the video, cover and caption into `studio/out/drive/<slug>/`, cuts the video into 7 MB pieces, and prints the video's size and SHA-256.
2. Upload, by the first route that is available:
   - **Google Drive for desktop** signed into the right account: copy the three files into the reel's folder under the mounted drive. Nothing else to do.
   - **The browser** (the owner's Chrome, signed into Drive): see below.
3. Check the file list in the reel's Drive folder shows all three files, and the video's size matches.
4. Add the folder's link to `private/drive.md`, and give the owner the link.

## Browser upload

Browser tools cannot use the system file picker, and their upload call is capped at about 10 MB, which is smaller than a reel. So the video goes into the page in pieces, is rejoined and checked there, and is then handed to Drive's own upload control.

1. Open the Drive root folder, confirm the account, and create the reel's folder (New, New folder). Open it.
2. In the page, add a staging file input and a holder:
   ```js
   window.__ee = { parts: {} };
   const inp = document.createElement('input');
   inp.type = 'file'; inp.multiple = true; inp.id = 'ee-up';
   inp.setAttribute('aria-label', 'ee staging file input');
   inp.style.cssText = 'position:fixed;top:4px;left:500px;z-index:99999;background:#fff;width:220px';
   inp.addEventListener('change', () => { for (const f of inp.files) window.__ee.parts[f.name] = f; });
   document.body.appendChild(inp);
   ```
3. With the browser's file-upload tool, put the caption and cover into that input (one call), then each video piece (one call per piece; a batch counts as one call).
4. Rejoin and check the video. The hash must equal the one `drive-stage.mjs` printed:
   ```js
   const keys = Object.keys(window.__ee.parts).filter(k => k.startsWith('<slug>.part.')).sort();
   const f = new File(keys.map(k => window.__ee.parts[k]), '<slug>.mp4', { type: 'video/mp4' });
   const h = await crypto.subtle.digest('SHA-256', await f.arrayBuffer());
   window.__ee.parts['<slug>.mp4'] = f;
   [...new Uint8Array(h)].map(b => b.toString(16).padStart(2, '0')).join('');
   ```
5. Catch Drive's own upload input instead of letting it open the system picker, then click New, File upload:
   ```js
   const orig = HTMLInputElement.prototype.click;
   HTMLInputElement.prototype.click = function () {
     if (this.type === 'file' && this.id !== 'ee-up') { window.__ee.driveInput = this; return; }
     return orig.apply(this, arguments);
   };
   ```
6. Hand the files to it:
   ```js
   const dt = new DataTransfer();
   for (const n of ['<slug>.mp4', '<slug>-cover.png', '<slug>-caption.txt']) dt.items.add(window.__ee.parts[n]);
   window.__ee.driveInput.files = dt.files;
   window.__ee.driveInput.dispatchEvent(new Event('change', { bubbles: true }));
   ```
   Drive uses each captured input once. For another batch, clear `window.__ee.driveInput` and click New, File upload again.
7. Wait for "uploads complete", check the list, close the tab.

To replace a video already in Drive (a re-render), send the new file with the same name into the same folder. Drive asks what to do: choose "Replace existing file". The old one stays in the file's version history.

A simulated drag-and-drop onto the file list does not work; Drive ignores it.

## Posting from the phone

Download the video from the Drive app to the phone (the preview that plays inside Drive is a lower-quality stream; the file is untouched), turn on "Upload at highest quality" in Instagram's media settings, and post on Wi-Fi. Do not pass the file through a messaging app; they recompress video.
