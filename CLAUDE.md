# 原神角色 𝕏 圖片搜尋

點選原神角色 → 產生 𝕏（Twitter）hashtag 搜尋網址 → 到 𝕏 找角色圖片。
純靜態網頁，部署在 GitHub Pages：https://twl-benchen.github.io/genshin-impact-search/
（從 `main` 分支發布，合併後約一兩分鐘生效）

使用者以繁體中文溝通，畫面文字、程式註解、commit 訊息都用繁體中文。

## 架構

沒有框架、沒有建置步驟，瀏覽器直接讀檔。

| 檔案 | 用途 |
|---|---|
| `index.html` | 整個網頁：CSS、HTML、JS 都在裡面 |
| `characters.js` | 角色與元素資料（`ELEMENTS`、`CHARACTERS`），同時支援瀏覽器 `<script>` 與 Node `require` |
| `img/characters/*`、`img/elements/*` | 本地頭像（200×200 WebP）與元素圖示（64×64 WebP），由腳本下載並轉檔，勿手動放 |
| `img/manifest.js` | 自動產生的本地圖片清單 `window.LOCAL_ICONS`，勿手動編輯 |
| `scripts/download-icons.mjs` | 下載 `characters.js` 裡的圖片到 `img/`、用 sharp 縮成小尺寸 WebP、產生 manifest、更新 `index.html` 的資料版本號 |
| `package.json` | 只給維護腳本用（sharp），網頁本身不需要建置；第一次在本機跑腳本前要 `npm install` |
| `.github/workflows/download-icons.yml` | `main` 上 `characters.js` 有變動時自動執行上面的腳本並提交（也可手動執行） |
| `merge.html` | 圖片合併下載頁（獨立頁面，首頁左上角按鈕進入） |
| `merge/ui.js` | 合併頁共用介面：資料夾分頁（圖片／影片，分頁記在網址 hash `#video`）、膠囊切換鈕的滑動動畫（`MergeUI`） |
| `merge/merge.css`、`merge/core.js` | 合併頁的樣式與程式（色票、`.gbtn` 從 `index.html` 複製一份，不共用） |
| `merge/x.js` | 貼 𝕏 連結抓圖：解析連結、呼叫 FxTwitter API、`fetchMedia`（不送 Referer）、錯誤訊息（解析函式可在 Node `require` 測試） |
| `merge/gif.js` | GIF／影片：下載 MP4、canvas 逐格擷取 + gifenc（module Worker）轉成 GIF |
| `manifest.json`、`sw.js`、`pwa.js` | PWA：可安裝成 App，Android 分享選單直達 `merge.html`（`pwa.js` 註冊 SW，兩個頁面都載入） |
| `img/app-icon-*.png`、`img/apple-touch-icon.png` | App 圖示，由 `scripts/generate-app-icons.mjs`（sharp）產生 |
| `README.md` | 只寫網站功能與用法（使用者要求）；不放開發者內容、不放致謝與聲明 |
| `docs/DEVELOPMENT.md` | 開發者說明（技術概要、檔案結構、本機執行、新增角色、維護腳本），README 不連過去 |
| `scripts/update-merge-version.mjs` | 依 `merge/*` 內容雜湊更新 `merge.html` 的 `?v=`；**改了 `merge/` 底下的檔案後一定要跑** |
| `k/`、`k/keywords.json`、`scripts/make-line-keyword-pages.py` | LINE 社群關鍵字圖卡頁：社群「自動回應」回一個 `k/<slug>/` 網址，LINE 預覽卡直接跳出大圖。新增：3:4 圖（建議 1200×1600）放 `k/img/`、`keywords.json` 加一行（slug 只用小寫英數與減號），再執行腳本（需要 Pillow，會一併產生 `k/index.html` 清單、刪掉 json 已移除的頁）。og:title／og:description 一律零寬空白、沒有 `<title>`、內文只有圖片；og:image 不加查詢字串、不寫 og:url（加了 LINE 預覽空白），換圖要改檔名。不從網站連過去 |

資料用 `<script>` 載入而不是 `fetch` JSON，這樣直接雙擊 `index.html`（`file://`）也能用。

### 角色資料格式（`characters.js`）

```js
{ id: 'Jean', name: '琴', element: 'Anemo', rarity: 5,
  tags: { en: 'Jean' },                               // 一般 hashtag（en/ja/tw/cn）
  common: { ja: 'ジン', tw: '琴', cn: '琴' },          // 選填：常見字 tag，只在進階搜尋時使用
  img: 'https://...HoYoWiki 官方圖...' },
```

- `id`：英文 hashtag，也是網址 hash 與圖片檔名用的唯一識別。
- `rarity`：4 或 5，決定卡片底色；`Other`（旅行者、派蒙等）一律 5。
- `tags`：沒有的語言就不寫。太常見的字（琴、砂糖、北斗、ジン、ガイア、レザー…）不放 `tags`，改放 `common`。
- 新增角色：在對應元素區塊加一行即可，推到 `main` 後 Action 會自動下載圖片。

### 搜尋語法（`index.html` 的 `termsFor` / `buildQuery`）

- 每個角色依「搜尋語言」設定取出 tag，同一角色內用 OR：`(#Klee OR #クレー OR #可莉)`。
- 進階搜尋開啟時，`common` 的 tag 會加上 #原神 限定：`(#琴 #原神)`。
- AND 模式：各角色的組之間用空格（同時出現）；OR 模式：全部攤平用 OR。
- 所選語言都沒有 tag 時，退回英文 tag，角色不會從搜尋中消失。
- 角色 tag 之後再加上條件（`buildSearchUrl`）：結果類型（`filter:media`／`filter:images`／`filter:videos`）、日期範圍（`since:`／`until:`）、熱門度門檻（`min_faves:`）。轉推一律排除（`-filter:retweets`），不提供選項（使用者要求）。OR 模式會先把 tag 整段用括號包起來，條件才會套用到全部角色。
- 𝕏 的 `until:` 不含當天，所以自訂的結束日期會自動加一天。
- 網址：`https://x.com/search?q=` + `encodeURIComponent(query)`，排序用網址參數（最新 `&f=live`、媒體分頁 `&f=media`，熱門不加）。

### 狀態

- 已選角色與元素篩選：存在網址 hash（`#c=Klee,Nahida&e=Pyro`），並備份到 localStorage（沒有 hash 時還原）。
- 設定面板（AND/OR、搜尋語言、結果類型、排序、日期範圍、熱門度門檻、進階搜尋）：存在 **sessionStorage**，只保留到分頁關閉。跳去 𝕏 再返回、重新整理都會保留；開新分頁或下次再來則回到預設（AND、四種語言全選、圖片與影片、熱門、不限日期、熱門度不限、進階搜尋關閉）。這是使用者的要求。

### 圖片載入順序

本地圖片（`LOCAL_ICONS`）→ `characters.js` 的原網址 → 顯示名稱首字的替代方塊。圖片都有 `loading="lazy"`。

### 圖片合併頁（`merge.html`）

- 使用流程：在 𝕏 看到一張圖拆成好幾張發 → 把圖加進來 → 合併成一張下載。所有處理都在瀏覽器本地完成，不上傳。
- **版面是資料夾分頁**（使用者要求）：標題下方「圖片」「影片」兩個分頁，分頁上顯示數量。貼連結的框在資料夾最上面、兩個分頁共用；圖片進「圖片」分頁（加入圖片／合併設定／預覽），GIF／影片進「影片」分頁，只要下載 GIF 時不必看到合併選單。
  - 抓到的只有影片 → 自動切到「影片」；只有圖片 → 切到「圖片」；兩種都有 → 留在原分頁。在「影片」分頁上傳或拖放圖片會切回「圖片」。
  - **沒有「抓取」按鈕，也沒有狀態膠囊**（使用者要求，覺得多餘、突兀）：貼上就自動抓，手動輸入時按 Enter（Shift+Enter 換行）；「會自動抓取」寫在 placeholder，抓取進度看下方結果列（抓取中… → ✓／!）。
  - 膠囊切換鈕與首頁設定面板相同：`::before` 的米白膠囊依 `--i`、`--n` 滑動（`MergeUI.updateSegmented()`）。程式改選項後（還原設定等）要呼叫它；使用者點選時由 `change` 事件自動更新。
  - 切回「圖片」分頁時要重畫預覽（隱藏時量不到預覽框寬度），由 `merge-tab` 事件通知。
- 分階段開發（使用者每階段測過才做下一階段）：
  1. 上傳圖片合併 ✅
  2. 貼 𝕏 連結抓圖 ✅（FxTwitter API `https://api.fxtwitter.com/status/{id}` → `tweet.media.photos[].url` 加 `?name=orig`；多篇同時抓、依貼上順序加入；在頁面任何地方貼上連結也會自動抓）
  3. GIF 下載 ✅（𝕏 的 GIF 是 MP4：每支影片提供「下載 MP4」「轉成 GIF」；幀率 原始/30/20/15/10、寬度 原始/480/320/240，預設都是最左邊的「原始」；進度條、取消；超過 900 幀先確認）
  - 選項排列（使用者要求）：預設值放最左邊，往右遞減。拼接方向是「橫式（左右）｜直式（上下）｜2×2」，預設橫式。
  - **2×2 只在剛好 4 張時出現**（使用者指定）：第 1、2 張一列、第 3、4 張一列；每列先縮放成同高，兩列再縮放成同寬（依「尺寸不同時」的放大／縮小）。設定可以存 `grid`，實際排列看 `effectiveDirection()`：張數不是 4 時暫時用橫式，回到 4 張自動恢復 2×2。張數改變時由 `syncDirectionUI()` 顯示／隱藏選項。
  - `MergeUI.updateSegmented()` 只算看得到的選項（`label:not([hidden])`），滑動膠囊在 2↔3 個選項間切換時位置才對。
  - 「原始」幀率：瀏覽器不提供影片幀率，`gif.js` 的 `detectMp4Fps` 直接讀 MP4 的 `mdhd`＋`stts`（影片軌）計算；讀不到（非 MP4）用 30。GIF 每幀至少 20ms，所以最高 50。
  - GIF 延遲以 10ms 為單位，`frameDelay` 用累加後取整，總長度與原影片一致（24fps 不會變快）；擷取時間取每格的中間點 `(i + 0.5) / fps`。
  - `detectMp4Fps`、`frameDelay` 可在 Node `require('./merge/gif.js')` 測試。
  4. Android 分享直達 ✅（manifest `share_target` GET → `merge.html?title=&text=&url=`；`x.js` 的 `readSharedLinks` 從三個參數找貼文連結自動開始抓，再用 `replaceState` 清掉參數，重新整理不會重抓）
- PWA 注意事項：
  - manifest 的 `start_url`、`scope`、`share_target.action`、圖示一律用**相對路徑**（以 manifest 網址解析，正式站會變成 `/genshin-impact-search/…`）。
  - `id` 要寫 `"genshin-impact-search/"`：`id` 是以**網域根目錄**解析的，寫 `"./"` 會變成 `twl-benchen.github.io/`，和同網域其他專案衝突。
  - `sw.js` **刻意不快取**（避免和 `?v=` 衝突），只接手頁面導覽、離線時顯示一行提示；其他請求完全不經過 SW（𝕏 媒體的 no-referrer 不受影響）。
  - iOS 不支援分享目標；`apple-touch-icon` 讓「加入主畫面」有圖示，SW 註冊失敗時什麼都不做。
  - 安裝與分享選單只能在正式網址（HTTPS、正確 scope）上實測，所以要合併到 `main` 後才能在 Android 測。本機可用 CDP `Page.getAppManifest`、`Page.getInstallabilityErrors` 檢查（Playwright 預設是無痕模式，會多一個 `in-incognito`，要用 `launchPersistentContext`）。
- **CORS 實測結果**（使用者在 Windows Chrome、Android Samsung Internet 測）：FxTwitter API ✅；pbs.twimg.com 圖片用 `fetch` → blob ✅（可畫進 canvas 匯出）。
- **video.twimg.com 看到其他網站的 Referer 會回 403**（使用者實測：加 `referrerPolicy: 'no-referrer'` 就回 200）。所以：
  - 所有 𝕏 媒體請求一律走 `MergeX.fetchMedia`（`fetch` + `referrerPolicy: 'no-referrer'`）→ blob → `URL.createObjectURL` 再給 `<video>`／canvas。
  - **不可**直接 `<video src=影片網址>`（`<video>` 不能設 referrerpolicy）。縮圖 `<img>` 要加 `referrerpolicy="no-referrer"`。
  - 不需要代理（曾提出的 Cloudflare Worker 方案已放棄）。
- GIF 編碼：gifenc 只有 ESM 能在瀏覽器用（另一版是 CommonJS），所以用 Blob URL 建 module Worker 在 Worker 裡 `import`；Worker 不能用時退回主執行緒 `import()`。測試時可設 `window.__GIF_NO_WORKER = true` 測備案。擷取時最多 6 幀等待編碼，避免記憶體暴增。
  - 測試頁的 `<img crossorigin>` 失敗是因為加了 `cb=` 參數，pbs.twimg.com 不接受未知參數；抓圖一律用 `fetch`。
- 圖片用 `<img>` + object URL 解碼（相容 iOS HEIC、自動依 EXIF 轉正）。清單與預覽只保留縮小版 canvas，下載時才一張張解碼原圖、畫完就釋放，避免手機記憶體不足。
- canvas 上限：iOS 面積 4096²、其他手機 8192×4096、桌面 1 億像素、單邊 32767；匯出前再實際建立 canvas 讀回一個像素確認，畫不出來就再縮小，並顯示提示。測試時可用 `window.__MERGE_MAX_AREA` 覆寫面積上限。
- 拖曳排序用 SortableJS（CDN，觸控也能用）；載入失敗時仍可用縮圖下方的 ◀ ▶ 排序。
- 合併設定存在 sessionStorage（與首頁設定同樣只保留到分頁關閉）。
- 支援 `navigator.share` 檔案分享的裝置多一顆「分享／存到相簿」（iOS 下載會進「檔案」而不是「照片」）。
- **只有一張圖時（使用者要求）**：第 2 張卡片標題改成「旋轉圖片」，隱藏合併選項（`.merge-only`：拼接方向、尺寸對齊、間距、背景色），改顯示向左轉／向右轉／轉 180°／還原；「輸出格式」保留。由 `syncSingleModeUI()` 控制。
  - 每張圖有 `rotation`（順時針 0／90／180／270）；`width`／`height` 一律是原圖尺寸，版面計算用 `itemWidth()`／`itemHeight()`（轉正後）。預覽與縮圖由 `basePreview` 轉好存回 `preview`／`thumb`；下載時解碼原圖再用 `drawRotated()` 畫。
  - 加入第二張後切回合併設定，已轉過的圖保留旋轉後的方向。單張下載的檔名用 `_rotated`。
  - 自動校正方向沒有做：EXIF 方向本來就會自動轉正；發文者故意轉向的圖沒有任何標記，要靠影像辨識才能判斷，不可靠。
  - `.option` 之間的間距用 `.option:not([hidden]) ~ .option:not([hidden])`，隱藏選項時才不會多出空白。

## 已完成的功能

- 元素篩選（再點一次同一元素恢復顯示全部）、角色多選
- 多語 hashtag（英／日／繁／簡）、AND／OR、進階搜尋（常見字 + #原神 限定）
- 結果類型（全部／圖片與影片／只有圖片／只有影片）、排序（熱門／最新／媒體分頁）、日期範圍（不限／7 天／30 天／一年／自訂）、熱門度門檻（不限／100+／500+／1000+ 讚）；轉推一律排除
- 右上角原神風格齒輪 → 從右側滑出的深藍設定面板（×、點背景、Esc 關閉；焦點鎖在面板內）
- 底部固定操作列：已選角色頭像與繁中 tag 上下對齊（點擊移除）、前往𝕏／複製網址／清空
- 原神介面風格：米白／深藍／金配色、膠囊按鈕、Noto Sans TC / Noto Serif TC
- 卡片淡淡的星級底色（五星金、四星紫）；選取時元素色細外框（55%）＋光暈（70%）；有選取時其他角色稍微變淡
- 背景淡米色漸層，選元素時帶一點該元素的顏色（`@property --tint` 讓漸層可以平滑轉換）
- 角色與元素都是 `<button aria-pressed>`，可鍵盤操作
- `<head>`：lang、charset、title、description、Open Graph、favicon
- 角色更新到 7.3（冰神安娜絲塔夏、達妮卡）
- 合併頁：拿掉貼連結框旁的狀態膠囊；拼接方向新增 2×2（剛好 4 張時才出現）
- 合併頁：選項預設值都在最左邊（拼接方向預設橫式；GIF 幀率／寬度預設「原始」，原始幀率從 MP4 讀取）
- 合併頁：抓取按鈕改成狀態膠囊（貼上／Enter 自動抓）、膠囊切換鈕改成與首頁相同的滑動動畫
- PWA：可安裝成 App，Android 從 𝕏 App 分享貼文可直達合併頁並自動抓圖／影片
- 圖片合併下載頁改成「圖片」「影片」資料夾分頁（共用貼連結框）
- 圖片合併下載頁階段 3：𝕏 GIF／影片可下載 MP4 或轉成 GIF（可調幀率與寬度、進度條、取消）
- 圖片合併下載頁階段 2：貼 𝕏 連結抓原圖（可一次多個連結），貼文不存在／私人帳號／沒有圖片／GIF 影片／API 掛掉都有中文提示；下載檔名為「作者_貼文ID_merged」
- 圖片合併下載頁（階段 1：上傳、拖曳排序、直式／橫式、對齊、間距、背景色、PNG／JPG、canvas 上限自動縮小）；首頁左上角有與齒輪同款的入口按鈕

## 重要決定（使用者指定，修改前先確認）

- 底部已選角色的 tag **一律顯示繁體中文**（`tags.tw` → `common.tw` → 名稱），與實際搜尋用哪些 tag 無關。
- Aloy 的中文用 **埃洛伊**（不是官方繁中的「亞蘿伊」）。
- 星級底色要「淡淡的」，不能影響整體畫面顏色。
- 選取的光暈不能太寬，避免影響隔壁角色。
- 標題副標是「(需要登入𝕏帳號)」。
- 首頁 LINE 社群圖示固定在**右下角**（放左邊會擋到角色），中心線與寬度對齊右上角齒輪的外圈；頁面底部留 70px，捲到底時不會蓋住最後一排。
- 設定面板底色參考 HoYoWiki 的深藍色（`#3A4357`）。面板順序：搜尋邏輯 → 搜尋語言（2×2）→ 結果類型（2×2）→ 排序 → 日期範圍 → 熱門度門檻 → 進階搜尋（最下面）。
- 改動先推到分支並提供預覽網址，使用者看過、說「直接併」後才開 PR 並合併。

## LINE 預覽卡實測結論（2026-12，測試頁 `t/`、`t2/` 已刪除）

- 3:4 直圖最大且不裁；比 3:4 更高的置中裁成 3:4；橫圖框約 16:9；1:1 會縮小加模糊邊。
- 框的大小只看比例，600×800 以上就清楚；JPG／PNG／WebP、約 8 MB 都抓得到；og:image:width/height 可省略。
- 文字區最矮：og:title 和 og:description 都放零寬空白（仍會留一塊固定高度的空白）；沒有 og:description 時 LINE 會拿網頁內文當說明。
- LINE 會快取預覽，同一網址要重測就加 `?v=2`。爬蟲不跑 JS。
- 第二輪（`t2/`，已刪除）：底部文字區拿不掉。直接貼 .jpg 網址沒有預覽卡；影片卡（og:video、twitter player）圖會變暗加播放鍵、文字區仍在；4:5、5:6 被左右裁成 3:4；完全不寫標題說明、網頁也沒字，跟零寬空白一樣高。`k/` 現在的做法就是最好的。

## 踩過的坑

- **雲端 session 連不到 HoYoverse 網域**（`*.hoyoverse.com`、`*.hoyolab.com`，403）。所以圖片改由 GitHub Action 下載。角色名稱與官方圖網址改從 npm 套件 `genshin-db` 取得：它的 `images.hoyowiki_icon` 就是 HoYoWiki 官方圖網址。
- **GitHub Pages 快取約 10 分鐘**：曾發生新的 `index.html` 配上快取裡舊的 `characters.js`（沒有 `rarity`），四星角色全部變成金色。現在 `characters.js` 和 `img/manifest.js` 的 `<script src>` 都帶 `?v=<資料內容雜湊>`，由 `download-icons.mjs` 自動更新。若手動改了 `characters.js` 而 Action 沒跑，記得在本機執行 `node scripts/download-icons.mjs`。
- **raw.githack 預覽也有快取**：用分支名稱的網址會看到舊版。給使用者預覽時要用指定 commit 的網址：
  `https://raw.githack.com/twl-Benchen/genshin-impact-search/<完整 commit SHA>/index.html`
- **圓角裁切失效**：在有 `backdrop-filter` 的操作列裡，`overflow: hidden` + `border-radius` 沒有裁到圖片。圖片本身要加 `border-radius: inherit`；小頭像外框改用 `border`，不要用 `box-shadow`。
- **flex 的 `gap` 會拆開文字**：按鈕裡 `前往𝕏<span>頁面</span>` 會變成「前往𝕏 頁面」，文字要整段包在同一個 `<span>` 裡。
- **`<button>` 內容預設垂直置中**：名稱換行時卡片會上下錯開，`.character` 要用 `flex-direction: column; justify-content: flex-start`。
- **`#Gaming`（嘉明）等英文名稱本身就是常見單字**，搜尋結果會混雜，目前尚未處理（見下一步）。
- **返回上一頁時瀏覽器會自己恢復勾選框**：曾發生只勾繁中 → 去 𝕏 → 返回後，畫面仍只勾繁中，但程式的設定已重設成四種語言，搜尋語法和畫面不一致。現在設定存在 sessionStorage，設定面板的 input 加了 `autocomplete="off"`，並在 `pageshow` 時用 `syncSettingsUI()` 讓畫面跟著設定走。
- **`package.json` 不能設 `"type": "module"`**：會讓 Node 把 `characters.js` 當成 ES module，`module.exports` 失效，腳本讀不到角色資料。腳本本身用 `.mjs` 就夠了。
- **雲端 session 連不到 cdn.jsdelivr.net、api.fxtwitter.com、pbs.twimg.com、video.twimg.com**（代理 403）。Playwright 測試時用 `page.route` 把 SortableJS、gifenc 的 CDN 網址換成 npm 裝下來的檔案；Playwright 的 Chromium 不支援 H.264，測試影片要用 `ffmpeg` 產生 VP9（要測「原始」幀率就用 VP9 放在 .mp4 容器）；𝕏／FxTwitter 的實際行為要請使用者在自己的瀏覽器測。
- **GitHub Pages 部署可能卡住**：7.2 合併後，下載圖片的 Action 馬上又提交一次，第一次部署被取消、第二次的「Deploy to GitHub Pages」卡在進行中超過 20 分鐘；API 查詢顯示進行中，取消卻回 409「不在進行中」、重新執行回 403「已在執行」。解法是推一個新的 commit 到 main 觸發全新部署。網站沒更新時，先到 Actions 看 `pages build and deployment` 有沒有完成。
- **在 Bash 裡 `pkill -f "http.server 8767"` 會連自己的 shell 一起殺掉**（指令列也含那段字）。改用 `pkill -f "http.server 876[0-9]"`，並放在獨立的指令裡。

## 測試方式

沒有自動化測試。改完用 Playwright（瀏覽器已預裝）實際操作並截圖：

```bash
python3 -m http.server 8767   # 在 repo 根目錄
```

```js
const { chromium } = require('playwright');
// 瀏覽器版本會隨容器更新，先 ls /opt/pw-browsers/ 找實際路徑（例如 chromium-1243/chrome-linux64/chrome）
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome' });
```

至少檢查：桌面（1440px）與手機（390px）、沒有水平捲動、選取／移除／清空、產生的搜尋語法、`pageerror` 為空。
雲端環境連不到 Google Fonts 與 HoYoverse，截圖會用預設字體；本地圖片在 `img/` 裡，可以正常顯示。

## 下一步（尚未做）

- 之後的新角色照 `characters.js` 的格式加（圖片網址用 HoYoWiki 官方圖，使用者通常會直接提供）。npm 的 genshin-db 可能還沒更新最新版本（7.2 時停在 7.1）；可以用 GitHub 上的 Enka 資料（`raw.githubusercontent.com/EnkaNetwork/API-docs/master/store/gi/avatars.json`）確認元素、星級（`QUALITY_ORANGE` 五星、`QUALITY_PURPLE` 四星），名稱查新聞或官方公告，圖片網址請使用者提供。
- 處理英文名稱是常見單字的角色（`#Gaming`、`#Amber`、`#Lisa`、`#Mona`…），例如加上 #原神 限定。
- 排除 AI 圖（`-#AIart -#AIイラスト` 等）。
- 角色名稱搜尋框。
- 卡片角落加小元素圖示。
- 深色模式。
- `og:image`（現在圖片已在 repo，可以指定分享預覽圖）。
- 已選角色很多時，𝕏 搜尋語法可能超過長度上限，可考慮提示或限制。
