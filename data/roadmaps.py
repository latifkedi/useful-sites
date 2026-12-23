# -*- coding: utf-8 -*-
"""Roadmaps: the wide maps of a field, after roadmap.sh, with more to read per stop.

A goal path (paths.py) is one line: fifteen records, one after another. A
roadmap is the whole field laid out: stages in order, and in each stage the
topics to learn there, every topic with a short explanation, the ideas it
covers and a reading list. roadmap.sh caps a topic at eight links; here a
topic carries the records the directory already has on it plus outside
resources, so most carry more.

Each topic is marked the way roadmap.sh marks its nodes:
  'ana'       the main line -- learn it, in this order
  'oneri'     recommended pick where there is a choice
  'alt'       an alternative to the recommended pick
  'serbest'   order not strict -- learn it whenever it is useful

A resource is either
  'host/path'                  a record already in the directory, by its URL
                               key (no scheme, no www); test_build.py fails if
                               it is not a record, or is archived or dead
  (type, title, url)           an outside resource; type is one of TYPES.
  (type, title, url, 'tr')     the same, in Turkish

Outside URLs are not in links.js, so the weekly link scan does not see them;
data/ci_roadmaps.py checks them instead (.github/workflows/roadmap-links.yml).

roadmap_pages.write() renders the pages:
  k/harita/<tr_slug>.html          Turkish
  k/en/roadmap/<en_slug>.html      English
plus an index in each language.
"""

# The resource kinds, in the order a topic lists them (roadmap.sh's order,
# with practice added: a lab or an exercise set is a kind of its own here).
TYPES = {
    'resmi':  ('Resmî belge', 'Official'),
    'acik':   ('Açık kaynak', 'Open source'),
    'makale': ('Makale', 'Article'),
    'kurs':   ('Kurs', 'Course'),
    'video':  ('Video', 'Video'),
    'kitap':  ('Kitap', 'Book'),
    'pratik': ('Alıştırma', 'Practice'),
}

KINDS = {
    'ana':     ('Ana yol', 'Main line'),
    'oneri':   ('Önerilen', 'Recommended'),
    'alt':     ('Alternatif', 'Alternative'),
    'serbest': ('Sıra serbest', 'Learn anytime'),
}


def T(tid, tr, en, desc, keys, res, kind='ana'):
    """One topic. desc and keys are (Turkish, English)."""
    return {'id': tid, 'tr': tr, 'en': en, 'kind': kind,
            'desc': desc, 'keys': keys, 'res': res}


def S(tr, en, topics):
    """One stage: a title in both languages and its topics in order."""
    return {'tr': tr, 'en': en, 'topics': topics}


# ---------------------------------------------------------------- front end
ON_YUZ = {
    'tr_slug': 'on-yuz', 'en_slug': 'frontend',
    'tr': 'Ön Yüz Geliştirici', 'en': 'Frontend Developer',
    'path': 'on-yuz-gelistirici',
    'intro': ('Tarayıcıda çalışan arayüzü yapan birinin haritası: önce web’in nasıl işlediği ve üç temel '
              'dil, sonra araçlar, bir çatı, kalite ve performans.',
              'The map for someone who builds what runs in the browser: first how the web works and the '
              'three core languages, then tooling, a framework, quality and performance.'),
    'stages': [
        S('Web nasıl çalışır', 'How the web works', [
            T('internet', 'İnternet ve HTTP', 'The internet and HTTP',
              ('Bir adres yazıldığında ne olduğunu bilmek, sonraki her hatayı okumayı kolaylaştırır: alan adı '
               'çözülür, bağlantı kurulur, istek gider, yanıt gelir.',
               'Knowing what happens when an address is typed makes every later bug easier to read: the name '
               'is resolved, a connection opens, a request goes out, a response comes back.'),
              ('DNS, alan adı, barındırma, HTTP istek ve yanıtı, HTTPS, tarayıcının işleyişi',
               'DNS, domain names, hosting, HTTP request and response, HTTPS, how browsers work'),
              ['dnsimple.com/comics/how-dns-works', 'dnsimple.com/comics/how-https-works', 'github.com/alex/what-happens-when',
               'github.com/bagder/http2-explained',
               ('resmi', 'MDN: An overview of HTTP', 'https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview'),
               ('makale', 'Cloudflare: What is DNS?', 'https://www.cloudflare.com/learning/dns/what-is-dns/'),
               ('makale', 'web.dev: How browsers work', 'https://web.dev/articles/howbrowserswork'),
               ('pratik', 'Julia Evans: Mess With DNS', 'https://messwithdns.net/')]),
        ]),
        S('Üç temel dil', 'The three core languages', [
            T('html', 'HTML', 'HTML',
              ('Sayfanın iskeleti ve anlamı. Doğru öğeyi seçmek (başlık, liste, form, düğme) hem erişilebilirliği '
               'hem arama motorlarını doğrudan etkiler.',
               "The page's skeleton and meaning. Choosing the right element (heading, list, form, button) "
               'shapes accessibility and search directly.'),
              ('Anlamsal öğeler, formlar ve doğrulama, bağlantılar, görseller, meta etiketleri',
               'Semantic elements, forms and validation, links, images, meta tags'),
              ['developer.mozilla.org/en-us', 'htmlreference.io', 'validator.w3.org',
               'github.com/diegocard/awesome-html5',
               ('kurs', 'MDN: Structuring content with HTML',
                'https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content'),
               ('kurs', 'web.dev: Learn HTML', 'https://web.dev/learn/html'),
               ('kurs', 'freeCodeCamp: Responsive Web Design',
                'https://www.freecodecamp.org/learn/2022/responsive-web-design/'),
               ('resmi', 'HTML Living Standard', 'https://html.spec.whatwg.org/multipage/')]),
            T('css', 'CSS', 'CSS',
              ('Görünüm ve yerleşim. Kutu modeli, Flexbox ve Grid oturmadan çatıya geçmek, sorunları çözmek yerine '
               'üstünü örter.',
               'Look and layout. Moving to a framework before the box model, Flexbox and Grid are settled '
               'papers over problems instead of solving them.'),
              ('Seçiciler ve öncelik, kutu modeli, Flexbox, Grid, konumlandırma, değişkenler, animasyon',
               'Selectors and specificity, box model, Flexbox, Grid, positioning, custom properties, animation'),
              ['cssreference.io', 'css-tricks.com', 'flexboxfroggy.com', 'cssgridgarden.com', 'cssdiner.com',
               'cssbattle.dev', 'github.com/micromata/awesome-css-learning',
               ('kurs', 'web.dev: Learn CSS', 'https://web.dev/learn/css'),
               ('makale', 'Josh W. Comeau: An Interactive Guide to Flexbox',
                'https://www.joshwcomeau.com/css/interactive-guide-to-flexbox/'),
               ('makale', 'CSS-Tricks: A Complete Guide to Grid',
                'https://css-tricks.com/snippets/css/complete-guide-grid/')]),
            T('javascript', 'JavaScript', 'JavaScript',
              ('Sayfaya davranış katan dil. Önce dilin kendisi (değişkenler, işlevler, nesneler, async), sonra DOM '
               've fetch; çatılar bunların üstüne kurulur.',
               'The language that gives a page behaviour. The language itself first (variables, functions, '
               'objects, async), then the DOM and fetch; frameworks sit on top of these.'),
              ('Sözdizimi, kapsam ve kapanışlar, diziler, nesneler, modüller, Promise ve async/await, DOM, fetch',
               'Syntax, scope and closures, arrays, objects, modules, promises and async/await, DOM, fetch'),
              ['javascript.info', 'eloquentjavascript.net', '30secondsofcode.org', 'jsexercises.com',
               'patterns.addy.ie', 'github.com/airbnb/javascript',
               ('resmi', 'MDN: JavaScript Guide', 'https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide'),
               ('kitap', "You Don't Know JS Yet", 'https://github.com/getify/You-Dont-Know-JS'),
               ('kurs', 'freeCodeCamp: JavaScript Algorithms and Data Structures',
                'https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures-v8/')]),
        ]),
        S('Araçlar', 'Tooling', [
            T('git', 'Git ve GitHub', 'Git and GitHub',
              ('Her değişikliği kaydetmek, geri almak ve başkalarıyla birleştirmek için. İş ilanlarının neredeyse '
               'hepsi bunu bildiğini varsayar.',
               'To record every change, undo it and merge it with others. Almost every job advert assumes you '
               'know it.'),
              ('commit, dal, birleştirme, rebase, uzak depo, pull request, .gitignore',
               'commit, branch, merge, rebase, remotes, pull requests, .gitignore'),
              ['git-scm.com/book/tr/v2', 'learngitbranching.js.org', 'ohshitgit.com', 'rogerdudler.github.io/git-guide',
               'gitexplorer.com', 'gitmastery.me',
               ('resmi', 'GitHub Docs: Get started', 'https://docs.github.com/en/get-started'),
               ('kurs', 'GitHub Skills', 'https://skills.github.com/')]),
            T('paket', 'Paket yöneticileri', 'Package managers',
              ('Başkasının yazdığı kütüphaneyi projeye almak ve sürümünü sabitlemek. npm varsayılandır; pnpm diski '
               've hızı, Yarn eski projelerde karşına çıkar.',
               "Bringing someone else's library into the project and pinning its version. npm is the default; "
               'pnpm saves disk and time, Yarn turns up in older projects.'),
              ('package.json, kilit dosyası, anlamsal sürüm, npm scripts, npx',
               'package.json, lockfiles, semantic versioning, npm scripts, npx'),
              ['github.com/sindresorhus/awesome-npm', 'github.com/ryanzim/awesome-npm-scripts',
               'github.com/antfu-collective/ni',
               ('resmi', 'npm Docs', 'https://docs.npmjs.com/'),
               ('resmi', 'pnpm', 'https://pnpm.io/motivation'),
               ('makale', 'Semantic Versioning 2.0.0', 'https://semver.org/')]),
            T('terminal', 'Terminal ve editör', 'Terminal and editor',
              ('Komut satırında rahat olmak her aracı hızlandırır. Editörün kısayollarını öğrenmek ise her gün geri '
               'dönen bir yatırım.',
               'Being at ease on the command line speeds up every tool. Learning your editor’s shortcuts pays '
               'back every day.'),
              ('Dizinlerde gezinme, boru ve yönlendirme, ortam değişkenleri, editör eklentileri',
               'Moving around directories, pipes and redirection, environment variables, editor extensions'),
              ['missing.csail.mit.edu', 'linuxcommand.org', 'code.visualstudio.com', 'github.com/viatsko/awesome-vscode',
               'tldr.sh',
               ('resmi', 'VS Code: Tips and Tricks', 'https://code.visualstudio.com/docs/getstarted/tips-and-tricks')],
              kind='serbest'),
        ]),
        S('Arayüzün kendisi', 'The interface itself', [
            T('duyarli', 'Duyarlı tasarım', 'Responsive design',
              ('Aynı sayfanın telefonda da masaüstünde de çalışması. Önce mobil düşünmek, ekran boyutuna göre '
               'yerleşimi değiştiren medya sorgularıyla birleşir.',
               'The same page working on a phone and on a desktop. Thinking mobile-first goes with media '
               'queries that change the layout by screen size.'),
              ('Görünüm alanı, medya ve kapsayıcı sorguları, göreli birimler, duyarlı görseller',
               'Viewport, media and container queries, relative units, responsive images'),
              ['csslayout.io', 'grid.layoutit.com', 'github.com/myshov/awesome-mobile-web-development',
               'caniuse.com',
               ('kurs', 'web.dev: Learn Responsive Design', 'https://web.dev/learn/design'),
               ('makale', 'MDN: Responsive web design',
                'https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Responsive_Design'),
               ('makale', 'Every Layout', 'https://every-layout.dev/')]),
            T('tailwind', 'Tailwind CSS', 'Tailwind CSS',
              ('Hazır sınıflarla, HTML içinde biçim vermek. Bugün yeni projelerde en yaygın seçim; CSS’i bilene '
               'hız kazandırır, bilmeyene ezber olur.',
               'Styling with ready-made classes inside the HTML. The most common pick in new projects today; '
               'it speeds up someone who knows CSS and becomes rote for someone who does not.'),
              ('Yardımcı sınıflar, tema, duyarlı önekler, bileşen çıkarma',
               'Utility classes, theme, responsive prefixes, extracting components'),
              ['tailwindcss.com', 'github.com/aniftyco/awesome-tailwindcss', 'uiverse.io',
               ('resmi', 'Tailwind CSS: Utility-first fundamentals',
                'https://tailwindcss.com/docs/styling-with-utility-classes'),
               ('acik', 'Tailwind UI blocks (Flowbite)', 'https://flowbite.com/docs/getting-started/introduction/'),
               ('acik', 'daisyUI', 'https://daisyui.com/docs/intro/')],
              kind='oneri'),
            T('bootstrap', 'Bootstrap ve diğer bileşen kitleri', 'Bootstrap and other component kits',
              ('Hazır bileşenlerle çabuk ve tutarlı bir arayüz. Yönetim panellerinde ve eski projelerde hâlâ çok '
               'yaygın.',
               'A quick, consistent interface from ready components. Still very common in admin panels and '
               'older projects.'),
              ('Izgara sistemi, bileşenler, tema değişkenleri',
               'Grid system, components, theme variables'),
              ['getbootstrap.com', 'bulma.io', 'mui.com', 'pure-css.github.io', 'github.com/websemantics/awesome-ant-design'],
              kind='alt'),
            T('erisilebilirlik', 'Erişilebilirlik', 'Accessibility',
              ('Ekran okuyucu ya da yalnız klavyeyle gezen biri için de çalışan arayüz. Pek çok ülkede yasal bir '
               'zorunluluk ve iyi HTML’in doğal sonucu.',
               'An interface that works for someone on a screen reader or a keyboard alone. A legal duty in '
               'many countries and the natural result of good HTML.'),
              ('WCAG, ARIA, odak yönetimi, renk karşıtlığı, alternatif metin',
               'WCAG, ARIA, focus management, colour contrast, alt text'),
              ['webaim.org', 'w3.org/wai/wcag22/quickref', 'a11yproject.com', 'wave.webaim.org',
               'webaim.org/resources/contrastchecker', 'accessibility-developer-guide.com',
               ('kurs', 'web.dev: Learn Accessibility', 'https://web.dev/learn/accessibility'),
               ('resmi', 'W3C: ARIA Authoring Practices Guide', 'https://www.w3.org/WAI/ARIA/apg/')]),
        ]),
        S('Bir çatı seç', 'Pick a framework', [
            T('typescript', 'TypeScript', 'TypeScript',
              ('Türleri olan JavaScript. Hataları tarayıcıya gitmeden yakalar; çoğu çatı ve iş ilanı artık '
               'varsayılan olarak bekliyor.',
               'JavaScript with types. It catches errors before they reach the browser; most frameworks and '
               'job adverts now expect it by default.'),
              ('Tür ek açıklamaları, arayüzler, birleşim türleri, generics, tsconfig',
               'Type annotations, interfaces, union types, generics, tsconfig'),
              [('resmi', 'TypeScript Handbook', 'https://www.typescriptlang.org/docs/handbook/intro.html'),
               ('kitap', 'TypeScript Deep Dive', 'https://basarat.gitbook.io/typescript/'),
               ('pratik', 'Type Challenges', 'https://github.com/type-challenges/type-challenges'),
               ('makale', 'Total TypeScript: Beginners tutorial', 'https://www.totaltypescript.com/tutorials'),
               ('pratik', 'TypeScript Playground', 'https://www.typescriptlang.org/play'),
               ('kurs', 'Exercism: TypeScript track', 'https://exercism.org/tracks/typescript'),
               ('makale', 'React TypeScript Cheatsheets', 'https://react-typescript-cheatsheet.netlify.app/')],
              kind='oneri'),
            T('react', 'React', 'React',
              ('En çok iş ilanı olan arayüz kütüphanesi. Bileşenler, durum ve tek yönlü veri akışı; ekosistemi '
               'çok geniş.',
               'The UI library with the most job adverts. Components, state and one-way data flow; a very wide '
               'ecosystem.'),
              ('JSX, bileşenler, props, durum, hook’lar, efektler, yönlendirme',
               'JSX, components, props, state, hooks, effects, routing'),
              ['react.dev/learn', 'github.com/enaqx/awesome-react', 'github.com/glauberfc/awesome-react-hooks',
               'react-hook-form.com',
               ('kurs', 'Full Stack Open (React)', 'https://fullstackopen.com/en/part1'),
               ('makale', 'React: Thinking in React', 'https://react.dev/learn/thinking-in-react')],
              kind='oneri'),
            T('vue-svelte-angular', 'Vue, Svelte ya da Angular', 'Vue, Svelte or Angular',
              ('React’e alternatifler. Vue öğrenmesi en yumuşak olanı, Svelte derleyiciyle en az kodu yazdırır, '
               'Angular büyük kurumsal projelerde yaygın.',
               'Alternatives to React. Vue is the gentlest to learn, Svelte has its compiler write the least '
               'code, Angular is common in large enterprise projects.'),
              ('Tek dosyalı bileşenler, reaktivite, bağımlılık enjeksiyonu (Angular)',
               'Single-file components, reactivity, dependency injection (Angular)'),
              ['angular.dev', 'github.com/thecomputerm/awesome-svelte', 'github.com/patrickjs/awesome-angular',
               ('resmi', 'Vue.js Guide', 'https://vuejs.org/guide/introduction.html'),
               ('kurs', 'Svelte Tutorial', 'https://svelte.dev/tutorial'),
               ('makale', 'htmx: hypermedia instead of a framework', 'https://htmx.org/essays/')],
              kind='alt'),
        ]),
        S('Kalite', 'Quality', [
            T('derleme', 'Derleme araçları ve linter', 'Build tools and linters',
              ('Kodu tarayıcının yükleyeceği küçük dosyalara çevirmek ve hataları yazarken yakalamak. Vite bugünün '
               'varsayılanı; ESLint ve Prettier hemen her projede.',
               'Turning code into small files for the browser to load and catching mistakes as you type. Vite '
               'is the default today; ESLint and Prettier are in nearly every project.'),
              ('Paketleyici, geliştirme sunucusu, modül çözümleme, ESLint, Prettier',
               'Bundler, dev server, module resolution, ESLint, Prettier'),
              ['github.com/dustinspecker/awesome-eslint', 'standardjs.com', 'autoprefixer.github.io',
               ('resmi', 'Vite: Getting Started', 'https://vite.dev/guide/'),
               ('resmi', 'ESLint: Getting Started', 'https://eslint.org/docs/latest/use/getting-started'),
               ('resmi', 'Prettier', 'https://prettier.io/docs/')]),
            T('test', 'Test', 'Testing',
              ('Değişiklik yaptıkça bir şeyi bozmadığını bilmek. Birim testleri hızlıdır, uçtan uca testler '
               'kullanıcının yaptığını tarayıcıda tekrarlar.',
               'Knowing a change broke nothing. Unit tests are fast; end-to-end tests replay what a user does '
               'in a real browser.'),
              ('Birim, bileşen ve uçtan uca test, Vitest, Playwright, Testing Library',
               'Unit, component and end-to-end tests, Vitest, Playwright, Testing Library'),
              ['playwright.dev', 'cypress.io', 'github.com/mxschmitt/awesome-playwright', 'saucedemo.com',
               'uitestingplayground.com', 'testautomationu.applitools.com',
               ('resmi', 'Vitest', 'https://vitest.dev/guide/'),
               ('resmi', 'Testing Library: Guiding principles', 'https://testing-library.com/docs/guiding-principles')]),
            T('web-guvenlik', 'Web güvenliğinin temelleri', 'Web security basics',
              ('Ön yüzün açtığı kapılar: XSS, güvenli olmayan bağımlılıklar, eksik başlıklar. Arka uç her şeyi '
               'korumaz; tarayıcıda yapılanın da sorumluluğu var.',
               'The doors a front end opens: XSS, unsafe dependencies, missing headers. The back end does not '
               'guard everything; what runs in the browser carries responsibility too.'),
              ('HTTPS, CORS, içerik güvenlik politikası (CSP), XSS, CSRF, güvenli çerezler',
               'HTTPS, CORS, Content Security Policy, XSS, CSRF, secure cookies'),
              ['infosec.mozilla.org/guidelines/web_security.html', 'cheatsheetseries.owasp.org', 'securityheaders.com',
               'csp-evaluator.withgoogle.com', 'observatory.mozilla.org', 'hacksplaining.com',
               ('resmi', 'MDN: Web security', 'https://developer.mozilla.org/en-US/docs/Web/Security'),
               ('resmi', 'OWASP Top 10', 'https://owasp.org/www-project-top-ten/')]),
        ]),
        S('İleri konular', 'Going further', [
            T('performans', 'Performans', 'Performance',
              ('Sayfanın hızlı açılması ve takılmadan çalışması. Önce ölç (Lighthouse, Core Web Vitals), sonra '
               'görselleri, yazı tiplerini ve JavaScript’i küçült.',
               'A page that opens fast and runs without stutter. Measure first (Lighthouse, Core Web Vitals), '
               'then trim images, fonts and JavaScript.'),
              ('Core Web Vitals, tembel yükleme, önbellek, kod bölme, görsel biçimleri',
               'Core Web Vitals, lazy loading, caching, code splitting, image formats'),
              ['web.dev', 'webpagetest.org', 'webhint.io',
               ('kurs', 'web.dev: Learn Performance', 'https://web.dev/learn/performance'),
               ('resmi', 'Chrome: Lighthouse', 'https://developer.chrome.com/docs/lighthouse/overview'),
               ('makale', 'web.dev: Core Web Vitals', 'https://web.dev/articles/vitals')]),
            T('ssr', 'Sunucuda çizim ve meta çatılar', 'Server rendering and meta-frameworks',
              ('Sayfayı sunucuda hazırlayıp göndermek: daha hızlı ilk görüntü ve arama motorlarına okunur içerik. '
               'Next.js, Nuxt, SvelteKit ve Astro bunu hazır getirir.',
               'Preparing the page on the server and sending it ready: a faster first view and content search '
               'engines can read. Next.js, Nuxt, SvelteKit and Astro bring this built in.'),
              ('SSR, SSG, hidrasyon, dosya tabanlı yönlendirme, statik site üreticileri',
               'SSR, SSG, hydration, file-based routing, static site generators'),
              ['gohugo.io', 'docusaurus.io',
               ('resmi', 'Next.js: Learn', 'https://nextjs.org/learn'),
               ('resmi', 'Astro Docs', 'https://docs.astro.build/en/getting-started/'),
               ('resmi', 'Nuxt', 'https://nuxt.com/docs/getting-started/introduction'),
               ('makale', 'web.dev: Rendering on the Web', 'https://web.dev/articles/rendering-on-the-web')],
              kind='serbest'),
            T('pwa', 'PWA ve tarayıcı API’leri', 'PWAs and browser APIs',
              ('Çevrimdışı çalışan, kurulabilen web uygulaması. Service worker ve manifest; bu sitenin kendisi de '
               'böyle çalışıyor.',
               'A web app that works offline and can be installed. Service workers and a manifest; this '
               'site works that way itself.'),
              ('Service worker, Cache API, web uygulaması manifesti, bildirimler, depolama',
               'Service workers, Cache API, web app manifest, notifications, storage'),
              ['webassembly.org',
               ('kurs', 'web.dev: Learn PWA', 'https://web.dev/learn/pwa'),
               ('resmi', 'MDN: Progressive web apps',
                'https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps'),
               ('resmi', 'MDN: Service Worker API',
                'https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API'),
               ('resmi', 'Chrome: Workbox', 'https://developer.chrome.com/docs/workbox'),
               ('makale', 'web.dev: Offline cookbook', 'https://web.dev/articles/offline-cookbook')],
              kind='serbest'),
            T('seo', 'SEO temelleri', 'SEO basics',
              ('Arama motorunun sayfayı bulup anlaması. Çoğu iyi HTML, hızlı sayfa ve anlamlı başlık meselesi.',
               'A search engine finding and understanding the page. Mostly a matter of good HTML, a fast page '
               'and meaningful titles.'),
              ('Başlık ve açıklama etiketleri, site haritası, yapılandırılmış veri, kanonik adres',
               'Title and description tags, sitemaps, structured data, canonical URLs'),
              ['cagrigungor.com/seo-kriterleri',
               ('resmi', 'Google Search Central: SEO Starter Guide',
                'https://developers.google.com/search/docs/fundamentals/seo-starter-guide'),
               ('resmi', 'Schema.org', 'https://schema.org/docs/gs.html'),
               ('resmi', 'Google Search Central: How Search works',
                'https://developers.google.com/search/docs/fundamentals/how-search-works'),
               ('makale', 'web.dev: Lighthouse SEO audits', 'https://developer.chrome.com/docs/lighthouse/seo'),
               ('resmi', 'MDN: The head metadata in HTML',
                'https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content/Webpage_metadata')],
              kind='serbest'),
        ]),
        S('Yaparak öğren', 'Learn by building', [
            T('proje', 'Projeler ve portfolyo', 'Projects and a portfolio',
              ('Okuduğunu bir tasarımı koda dökerek pekiştir. Gerçek tasarımlarla çalışan siteler, bir iş '
               'başvurusunda gösterilecek işi de üretir.',
               'Make what you read stick by turning a design into code. Sites with real designs also produce '
               'work to show in a job application.'),
              ('Tasarımdan koda, API’den veri çekme, yayınlama, README yazma',
               'Design to code, fetching from an API, deploying, writing a README'),
              ['frontendmentor.io', 'devchallenges.io', 'theodinproject.com', 'freecodecamp.org',
               'github.com/florinpop17/app-ideas', 'github.com/microsoft/web-dev-for-beginners', 'todomvc.com',
               'github.com/thedaviddias/front-end-checklist']),
        ]),
    ],
}


# ----------------------------------------------------------------- back end
ARKA_UC = {
    'tr_slug': 'arka-uc', 'en_slug': 'backend',
    'tr': 'Arka Uç Geliştirici', 'en': 'Backend Developer',
    'path': 'arka-uc-gelistirici',
    'intro': ('Sunucuda çalışan kodu yazan birinin haritası: HTTP ve Linux, bir dil, veritabanı, API tasarımı, '
              'sonra ölçek, güvenlik ve yayına alma.',
              'The map for someone who writes the code that runs on the server: HTTP and Linux, one language, '
              'a database, API design, then scale, security and shipping.'),
    'stages': [
        S('Zemin', 'Groundwork', [
            T('http', 'İnternet ve HTTP', 'The internet and HTTP',
              ('Arka uç, gelen bir HTTP isteğine yanıt vermekten ibaret. Yöntemler, durum kodları ve başlıklar '
               'her hatanın dilidir.',
               'A back end is, at heart, answering an HTTP request. Methods, status codes and headers are the '
               'language every bug speaks.'),
              ('Yöntemler, durum kodları, başlıklar, çerezler, DNS, HTTPS ve TLS',
               'Methods, status codes, headers, cookies, DNS, HTTPS and TLS'),
              ['dnsimple.com/comics/how-dns-works', 'dnsimple.com/comics/how-https-works', 'github.com/alex/what-happens-when', 'github.com/bagder/http2-explained',
               'httpbin.org', 'curl.se', 'httpie.io',
               ('resmi', 'MDN: HTTP', 'https://developer.mozilla.org/en-US/docs/Web/HTTP'),
               ('makale', 'Cloudflare Learning Center', 'https://www.cloudflare.com/learning/')]),
            T('linux', 'Linux ve komut satırı', 'Linux and the command line',
              ('Sunucuların neredeyse hepsi Linux. Dosyalar, izinler, süreçler ve günlükler arasında rahatça '
               'dolaşabilmek, yayına almanın ön koşulu.',
               'Almost every server runs Linux. Moving easily among files, permissions, processes and logs is '
               'a precondition for shipping.'),
              ('Dosya sistemi, izinler, süreçler, paket yönetimi, SSH, systemd, günlükler',
               'File system, permissions, processes, package management, SSH, systemd, logs'),
              ['labex.io/linuxjourney', 'linuxcommand.org', 'missing.csail.mit.edu', 'github.com/jlevy/the-art-of-command-line',
               'tldr.sh', 'explainshell.com', 'mywiki.wooledge.org/bashguide', 'shellcheck.net',
               ('pratik', 'OverTheWire: Bandit', 'https://overthewire.org/wargames/bandit/')]),
            T('git', 'Git', 'Git',
              ('Kodun geçmişi ve ekip çalışmasının temeli. Dallanma ve pull request akışı, her işyerinin ortak '
               'dili.',
               'The history of the code and the base of teamwork. Branching and the pull request flow are the '
               'shared language of every workplace.'),
              ('commit, dal, birleştirme, rebase, uzak depo, pull request',
               'commit, branch, merge, rebase, remotes, pull requests'),
              ['git-scm.com/book/tr/v2', 'learngitbranching.js.org', 'ohshitgit.com', 'gitexplorer.com',
               ('kurs', 'GitHub Skills', 'https://skills.github.com/'),
               ('makale', 'Atlassian: Git tutorials', 'https://www.atlassian.com/git/tutorials')]),
        ]),
        S('Bir dil seç', 'Pick a language', [
            T('python', 'Python', 'Python',
              ('Okunması kolay, kütüphanesi bol ve Türkçe kaynağı en çok olan seçim. Django ve FastAPI ile web’e, '
               'aynı dille veri ve yapay zekâya geçiş kolay.',
               'Easy to read, rich in libraries and with the most Turkish material. Django and FastAPI take it '
               'to the web, and the same language leads on to data and AI.'),
              ('Veri türleri, işlevler, sınıflar, modüller, sanal ortam (venv, uv), tür ipuçları',
               'Data types, functions, classes, modules, virtual environments (venv, uv), type hints'),
              ['python.yazbel.com', 'docs.python-guide.org/writing/style', 'greenteapress.com/wp/think-python-2e',
               'snakify.org/en', 'pythontutor.com', 'docs.astral.sh/uv', 'github.com/gto76/python-cheatsheet',
               ('resmi', 'The Python Tutorial', 'https://docs.python.org/3/tutorial/'),
               ('resmi', 'Python Eğitimi (Türkçe)', 'https://docs.python.org/tr/3/tutorial/', 'tr')],
              kind='oneri'),
            T('node', 'Node.js', 'Node.js',
              ('Ön yüzde JavaScript bilen biri için en kısa yol: aynı dil, sunucuda. Olay döngüsü ve asenkron '
               'akış iyi anlaşılmalı.',
               'The shortest route for someone who knows JavaScript from the front end: the same language, on '
               'the server. The event loop and async flow need to be understood well.'),
              ('Olay döngüsü, modüller, npm, akışlar, Express ya da Fastify',
               'Event loop, modules, npm, streams, Express or Fastify'),
              ['nodejs.org/learn', 'expressjs.com', 'github.com/sindresorhus/awesome-nodejs', 'pm2.keymetrics.io',
               ('acik', 'Node.js Best Practices', 'https://github.com/goldbergyoni/nodebestpractices'),
               ('resmi', 'Fastify', 'https://fastify.dev/docs/latest/')],
              kind='alt'),
            T('go-java', 'Go ya da Java', 'Go or Java',
              ('Go küçük, hızlı ve eşzamanlılıkta güçlü; bulut araçlarının çoğu onunla yazılı. Java ve Spring ise '
               'büyük kurumların ve bankaların omurgası.',
               'Go is small, fast and strong at concurrency; most cloud tooling is written in it. Java with '
               'Spring is the backbone of large companies and banks.'),
              ('Go: goroutine, kanal, modüller. Java: JVM, Maven/Gradle, Spring Boot',
               'Go: goroutines, channels, modules. Java: JVM, Maven/Gradle, Spring Boot'),
              ['go.dev/tour/welcome/1', 'gobyexample.com', 'go.dev', 'dev.java/learn', 'spring.io/projects/spring-boot',
               'docs.oracle.com/javase/tutorial', 'exercism.org',
               ('resmi', 'Effective Go', 'https://go.dev/doc/effective_go'),
               ('resmi', 'Spring Guides', 'https://spring.io/guides')],
              kind='alt'),
        ]),
        S('Veri', 'Data', [
            T('sql', 'İlişkisel veritabanları ve SQL', 'Relational databases and SQL',
              ('Çoğu uygulamanın verisi tablolarda durur. SQL’i yazabilmek, şemayı tasarlayabilmek ve bir sorgunun '
               'neden yavaş olduğunu anlayabilmek temel beceri.',
               "Most applications keep their data in tables. Writing SQL, designing a schema and seeing why a "
               'query is slow are core skills.'),
              ('SELECT ve JOIN, normalizasyon, indeksler, işlemler (ACID), göç (migration), ORM',
               'SELECT and JOIN, normalisation, indexes, transactions (ACID), migrations, ORMs'),
              ['sqlbolt.com', 'sqlzoo.net/wiki/sql_tutorial', 'selectstarsql.com', 'pgexercises.com',
               'neon.com/postgresql/tutorial', 'use-the-index-luke.com', 'modern-sql.com', 'sqlite.org',
               'youtube.com/watch?v=ot1rerkflnq', 'dbdiagram.io',
               ('resmi', 'PostgreSQL Tutorial (official)', 'https://www.postgresql.org/docs/current/tutorial.html')]),
            T('nosql', 'NoSQL ve önbellek', 'NoSQL and caching',
              ('Her veri tabloya uymaz: belge, anahtar-değer ve grafik veritabanları farklı işleri iyi yapar. '
               'Redis ise hemen her sistemde önbellek ve kuyruk olarak durur.',
               'Not all data fits a table: document, key-value and graph stores each do some jobs well. Redis '
               'sits in almost every system as a cache and a queue.'),
              ('Belge (MongoDB), anahtar-değer (Redis), önbellek stratejileri, TTL, CAP teoremi',
               'Documents (MongoDB), key-value (Redis), caching strategies, TTL, CAP theorem'),
              ['redis.io/docs/latest', 'learn.mongodb.com', 'github.com/ramnes/awesome-mongodb', 'redis.io/insight',
               'youtube.com/watch?v=ppqazmtznom',
               ('resmi', 'Redis University', 'https://university.redis.io/'),
               ('makale', 'AWS: Caching best practices', 'https://aws.amazon.com/caching/best-practices/')],
              kind='serbest'),
        ]),
        S('API', 'APIs', [
            T('rest', 'REST API tasarımı', 'REST API design',
              ('Uygulamanın dışa açılan yüzü. Kaynak adları, doğru durum kodları, sayfalama ve sürümleme, '
               'kullananın işini kolaylaştırır; OpenAPI ile belgelenir.',
               "The application's public face. Resource names, correct status codes, pagination and "
               'versioning make it easy to use; OpenAPI documents it.'),
              ('Kaynaklar ve yöntemler, durum kodları, sayfalama, sürümleme, OpenAPI, idempotency',
               'Resources and methods, status codes, pagination, versioning, OpenAPI, idempotency'),
              ['fastapi.tiangolo.com', 'swagger.io', 'petstore.swagger.io', 'postman.com', 'insomnia.rest',
               'jsonplaceholder.typicode.com', 'youtube.com/watch?v=xvfmue-36kc', 'github.com/public-apis/public-apis',
               ('makale', 'Microsoft: Web API design best practices',
                'https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design'),
               ('resmi', 'OpenAPI Specification', 'https://spec.openapis.org/oas/latest.html')]),
            T('graphql', 'GraphQL ve gerçek zaman', 'GraphQL and real time',
              ('İstemcinin ne istediğini kendisinin söylediği sorgu dili; bir de sohbet ve bildirim gibi anlık '
               'işler için WebSocket.',
               'A query language where the client says what it wants; plus WebSocket for live work such as '
               'chat and notifications.'),
              ('Şema, sorgu ve mutasyon, çözücüler, WebSocket, sunucu olayları (SSE)',
               'Schema, queries and mutations, resolvers, WebSocket, server-sent events'),
              ['graphql.org', 'graphql.guide', 'countries.trevorblades.com', 'socket.io',
               ('resmi', 'MDN: WebSockets API', 'https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API'),
               ('kurs', 'How to GraphQL', 'https://www.howtographql.com/')],
              kind='alt'),
            T('kimlik', 'Kimlik doğrulama ve yetkilendirme', 'Authentication and authorisation',
              ('Kimin geldiğini ve neye dokunabileceğini bilmek. Parolayı doğru saklamak, oturum ya da token '
               'seçmek ve OAuth akışını anlamak burada.',
               'Knowing who is calling and what they may touch. Storing passwords properly, choosing sessions '
               'or tokens and understanding the OAuth flow live here.'),
              ('Parola özetleme, oturum ve çerez, JWT, OAuth 2.0 ve OpenID Connect, rol tabanlı erişim',
               'Password hashing, sessions and cookies, JWT, OAuth 2.0 and OpenID Connect, role-based access'),
              ['cheatsheetseries.owasp.org', 'gorest.co.in',
               ('makale', 'OAuth 2.0 Simplified', 'https://www.oauth.com/'),
               ('resmi', 'jwt.io: Introduction', 'https://jwt.io/introduction'),
               ('resmi', 'OWASP: Authentication Cheat Sheet',
                'https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html'),
               ('resmi', 'OWASP: Password Storage Cheat Sheet',
                'https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html')]),
            T('cati', 'Bir web çatısı', 'A web framework',
              ('Yönlendirme, doğrulama, ORM ve yönetim paneli gibi tekrar eden işleri hazır getirir. Seçtiğin dilin '
               'en yaygın çatısıyla başla.',
               'It brings routing, validation, an ORM and an admin panel ready-made. Start with the most common '
               'framework for your language.'),
              ('Django ya da FastAPI (Python), Express (Node), Spring Boot (Java), ara katmanlar',
               'Django or FastAPI (Python), Express (Node), Spring Boot (Java), middleware'),
              ['docs.djangoproject.com/en/6.0', 'tutorial.djangogirls.org/en', 'fastapi.tiangolo.com',
               'flask.palletsprojects.com/en/stable',
               'blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-i-hello-world', 'tangowithdjango.com',
               'ccbv.co.uk', 'github.com/mjhea0/awesome-fastapi']),
        ]),
        S('Sağlam yazılım', 'Robust software', [
            T('test-be', 'Test', 'Testing',
              ('Birim testleri mantığı, entegrasyon testleri veritabanı ve API ile birlikte çalışmayı sınar. Test '
               'olmadan yapılan her değişiklik bir kumar.',
               'Unit tests check the logic; integration tests check it working with the database and the API. '
               'Every change without tests is a gamble.'),
              ('Birim ve entegrasyon testi, pytest, sahte nesneler (mock), test veritabanı, kapsam',
               'Unit and integration tests, pytest, mocks, test databases, coverage'),
              ['apichallenges.com', 'restful-booker.herokuapp.com', 'serverest.dev', 'beeceptor.com',
               'generatedata.com', 'mailtrap.io',
               ('resmi', 'pytest: Get started', 'https://docs.pytest.org/en/stable/getting-started.html'),
               ('makale', 'Martin Fowler: The Practical Test Pyramid',
                'https://martinfowler.com/articles/practical-test-pyramid.html')]),
            T('kuyruk', 'Kuyruklar ve arka plan işleri', 'Queues and background jobs',
              ('E-posta göndermek ya da rapor üretmek gibi yavaş işleri isteğin dışına almak. Mesaj kuyrukları, '
               'servisleri birbirinden de ayırır.',
               'Moving slow work like sending mail or building a report out of the request. Message queues '
               'also decouple services from one another.'),
              ('İş kuyruğu, yayınla-abone ol, yeniden deneme, ölü mektup kuyruğu, zamanlanmış işler',
               'Job queues, publish-subscribe, retries, dead-letter queues, scheduled jobs'),
              ['rabbitmq.com/tutorials', 'docs.celeryq.dev/en/stable', 'temporal.io', 'crontab-generator.org',
               ('resmi', 'Apache Kafka: Introduction', 'https://kafka.apache.org/intro'),
               ('makale', 'AWS: What is a message queue?', 'https://aws.amazon.com/message-queue/')],
              kind='serbest'),
            T('tasarim', 'Tasarım kalıpları ve temiz kod', 'Design patterns and clean code',
              ('Kod büyüdükçe düzen önem kazanır. Kalıpları ezberlemek değil, hangi sorunu çözdüklerini tanımak '
               'işe yarar.',
               'Structure matters more as code grows. What helps is not memorising patterns but recognising the '
               'problem each one solves.'),
              ('SOLID, yeniden düzenleme, katmanlı mimari, bağımlılık enjeksiyonu',
               'SOLID, refactoring, layered architecture, dependency injection'),
              ['refactoring.guru', 'docs.quantifiedcode.com/python-anti-patterns',
               'patterns.addy.ie',
               ('makale', 'Martin Fowler: Refactoring catalog', 'https://refactoring.com/catalog/'),
               ('kitap', 'The Twelve-Factor App', 'https://12factor.net/'),
               ('makale', 'Martin Fowler: Microservices', 'https://martinfowler.com/articles/microservices.html')],
              kind='serbest'),
        ]),
        S('Yayına al', 'Ship it', [
            T('docker-be', 'Docker ve konteynerler', 'Docker and containers',
              ('“Bende çalışıyor” sorununun çaresi: uygulamayı bağımlılıklarıyla birlikte paketlemek. Bugün '
               'neredeyse her yayına alma bir konteynerle başlar.',
               'The cure for "works on my machine": packing the app with its dependencies. Almost every deploy '
               'starts with a container today.'),
              ('Dockerfile, imaj ve katmanlar, docker compose, ortam değişkenleri, hacimler',
               'Dockerfile, images and layers, docker compose, environment variables, volumes'),
              ['fromlatest.io', 'labs.iximiuz.com', 'killercoda.com', 'portainer.io', 'youtube.com/@techworldwithnana',
               ('resmi', 'Docker: Get started', 'https://docs.docker.com/get-started/'),
               ('resmi', 'Docker Compose', 'https://docs.docker.com/compose/')]),
            T('sunucu', 'Web sunucusu ve barındırma', 'Web servers and hosting',
              ('Uygulamanın önünde bir ters vekil sunucu (nginx), HTTPS sertifikası ve bir yer: bir VPS ya da '
               'kodu kendisi çalıştıran bir platform.',
               'A reverse proxy in front of the app (nginx), an HTTPS certificate and somewhere to run: a VPS '
               'or a platform that runs the code for you.'),
              ('Ters vekil, yük dengeleme, TLS sertifikası, VPS, PaaS, alan adı ve DNS kaydı',
               'Reverse proxy, load balancing, TLS certificates, VPS, PaaS, domains and DNS records'),
              ['nginx.org/en/docs', 'certbot.eff.org', 'render.com', 'railway.com', 'fly.io', 'coolify.io', 'dokku.com',
               'hetzner.com', 'oracle.com/cloud/free',
               ('resmi', "Let's Encrypt: How it works", 'https://letsencrypt.org/how-it-works/')]),
            T('guvenlik-be', 'Güvenlik', 'Security',
              ('Arka uç saldırıların asıl hedefi. Enjeksiyon, kırık erişim kontrolü ve sızan gizli anahtarlar en '
               'sık görülen hatalar.',
               'The back end is the real target of attacks. Injection, broken access control and leaked secrets '
               'are the most common mistakes.'),
              ('OWASP Top 10, SQL enjeksiyonu, girdi doğrulama, gizli anahtar yönetimi, hız sınırlama',
               'OWASP Top 10, SQL injection, input validation, secret management, rate limiting'),
              ['cheatsheetseries.owasp.org', 'portswigger.net/web-security', 'hacksplaining.com',
               'owasp.org/www-project-juice-shop', 'github.com/owasp/asvs', 'securityheaders.com',
               ('resmi', 'OWASP Top 10', 'https://owasp.org/www-project-top-ten/'),
               ('resmi', 'OWASP API Security Top 10', 'https://owasp.org/API-Security/')]),
            T('sistem', 'Sistem tasarımı', 'System design',
              ('Bir uygulama milyonlarca kullanıcıya nasıl büyür: önbellek, çoğaltma, parçalama, kuyruk. Kıdemli '
               'mülakatların da ana konusu.',
               'How an application grows to millions of users: caching, replication, sharding, queues. Also the '
               'main subject of senior interviews.'),
              ('Yatay ölçekleme, yük dengeleme, çoğaltma ve parçalama, CDN, tutarlılık, mikroservisler',
               'Horizontal scaling, load balancing, replication and sharding, CDN, consistency, microservices'),
              ['github.com/donnemartin/system-design-primer', 'systemdesign.one', 'github.com/danluu/post-mortems',
               'cstack.github.io/db_tutorial',
               ('kitap', 'Designing Data-Intensive Applications (özet notları)',
                'https://github.com/keyvanakbary/learning-notes/blob/master/books/designing-data-intensive-applications.md'),
               ('makale', 'ByteByteGo: System Design 101', 'https://github.com/ByteByteGoHq/system-design-101'),
               'highscalability.com'],
              kind='serbest'),
        ]),
    ],
}


# ------------------------------------------------------------------- devops
DEVOPS = {
    'tr_slug': 'devops', 'en_slug': 'devops',
    'tr': 'DevOps Mühendisi', 'en': 'DevOps Engineer',
    'path': 'oz-barindirma',
    'intro': ('Yazılımı güvenilir biçimde yayına alan ve ayakta tutan birinin haritası: Linux ve ağ, otomasyon, '
              'konteynerler, altyapıyı kodla kurmak, izleme ve olaylara müdahale.',
              'The map for someone who ships software reliably and keeps it running: Linux and networking, '
              'automation, containers, infrastructure as code, monitoring and incident response.'),
    'stages': [
        S('Sistem temeli', 'Systems foundation', [
            T('linux-d', 'Linux', 'Linux',
              ('DevOps’un ana çalışma ortamı. Süreçler, servisler, dosya izinleri ve günlükler arasında hızla '
               'dolaşabilmek gerekir.',
               'The main working environment of DevOps. You need to move quickly among processes, services, '
               'file permissions and logs.'),
              ('Dosya sistemi, kullanıcılar ve izinler, systemd, süreçler, paket yönetimi, günlükler, performans',
               'File system, users and permissions, systemd, processes, package management, logs, performance'),
              ['labex.io/linuxjourney', 'linuxcommand.org', 'ryanstutorials.net/linuxtutorial', 'missing.csail.mit.edu',
               'roadmap.sh/linux', 'brendangregg.com', 'linuxguideandhints.com', 'selinuxgame.org/index.html',
               ('pratik', 'OverTheWire: Bandit', 'https://overthewire.org/wargames/bandit/'),
               ('resmi', 'Red Hat: Linux fundamentals', 'https://www.redhat.com/en/topics/linux')]),
            T('ag-d', 'Ağ temelleri', 'Networking basics',
              ('Servisler birbirine ağ üzerinden konuşur. IP, port, DNS ve güvenlik duvarını bilmeden bir '
               'bağlantı sorununu çözmek tahmine kalır.',
               'Services talk to each other over the network. Without IP, ports, DNS and firewalls, fixing a '
               'connection problem is guesswork.'),
              ('IP ve alt ağ, TCP/UDP, portlar, DNS, HTTP, yük dengeleyici, güvenlik duvarı',
               'IP and subnets, TCP/UDP, ports, DNS, HTTP, load balancers, firewalls'),
              ['dnsimple.com/comics/how-dns-works', 'youtube.com/watch?v=fqbbpa0advs', 'wireshark.org/#download', 'curl.se',
               'professormesser.com', 'intodns.com',
               ('makale', 'Cloudflare: What is a load balancer?',
                'https://www.cloudflare.com/learning/performance/what-is-load-balancing/'),
               ('kitap', 'Computer Networking: A Top-Down Approach (resources)', 'https://gaia.cs.umass.edu/kurose_ross/')]),
            T('betik', 'Betik yazma', 'Scripting',
              ('Tekrar eden işi otomatikleştirmek DevOps’un özü. Küçük işler için Bash, daha karmaşık işler için '
               'Python yeter.',
               'Automating repeated work is the core of DevOps. Bash for small jobs and Python for more complex '
               'ones are enough.'),
              ('Bash değişkenleri ve döngüler, boru hatları, cron, Python ile otomasyon, YAML ve JSON',
               'Bash variables and loops, pipelines, cron, automating with Python, YAML and JSON'),
              ['mywiki.wooledge.org/bashguide', 'guide.bash.academy', 'tldp.org/ldp/abs/html', 'learnshell.org',
               'shellcheck.net', 'explainshell.com', 'python.yazbel.com', 'yamllint.com', 'crontab-generator.org']),
        ]),
        S('Sürekli teslim', 'Continuous delivery', [
            T('git-d', 'Git ve iş akışları', 'Git and workflows',
              ('Altyapı dahil her şey depoda durur. Dal stratejisi, pull request incelemesi ve etiketler, teslimatın '
               'başladığı yer.',
               'Everything, infrastructure included, lives in the repository. Branch strategy, pull request review '
               'and tags are where delivery starts.'),
              ('Dal stratejileri, pull request, etiket ve sürüm, monorepo',
               'Branching strategies, pull requests, tags and releases, monorepos'),
              ['git-scm.com/book/tr/v2', 'learngitbranching.js.org', 'ohshitgit.com',
               ('makale', 'Atlassian: Comparing workflows', 'https://www.atlassian.com/git/tutorials/comparing-workflows'),
               ('makale', 'trunkbaseddevelopment.com', 'https://trunkbaseddevelopment.com/'),
               ('makale', 'Conventional Commits', 'https://www.conventionalcommits.org/tr/v1.0.0/', 'tr')]),
            T('cicd', 'CI/CD', 'CI/CD',
              ('Her değişikliğin kendiliğinden derlenip test edilip yayına çıkması. GitHub Actions bugün en kolay '
               'başlangıç; GitLab CI ve Jenkins de çok yaygın.',
               'Every change built, tested and shipped by itself. GitHub Actions is the easiest start today; '
               'GitLab CI and Jenkins are very common too.'),
              ('İş akışı dosyası, tetikleyiciler, iş ve adımlar, gizli değişkenler, önbellek, ortamlar',
               'Workflow files, triggers, jobs and steps, secrets, caching, environments'),
              ['github.com/sdras/awesome-actions', 'earthly.dev',
               ('resmi', 'GitHub Actions: Quickstart', 'https://docs.github.com/en/actions/writing-workflows/quickstart'),
               ('resmi', 'GitLab CI/CD', 'https://docs.gitlab.com/ci/'),
               ('resmi', 'Jenkins: Guided tour', 'https://www.jenkins.io/doc/pipeline/tour/getting-started/'),
               ('makale', 'Martin Fowler: Continuous Integration',
                'https://martinfowler.com/articles/continuousIntegration.html')]),
        ]),
        S('Konteynerler', 'Containers', [
            T('docker-d', 'Docker', 'Docker',
              ('Uygulamayı her yerde aynı çalışan bir pakete dönüştürmek. Küçük ve güvenli imaj yazmak ayrı bir '
               'beceri.',
               'Turning the app into a package that runs the same everywhere. Writing small, safe images is a '
               'skill of its own.'),
              ('Dockerfile, çok aşamalı derleme, imaj kayıt defteri, compose, ağ ve hacimler',
               'Dockerfile, multi-stage builds, image registries, compose, networks and volumes'),
              ['fromlatest.io', 'labs.iximiuz.com', 'killercoda.com', 'portainer.io', 'goharbor.io',
               'youtube.com/@techworldwithnana',
               ('resmi', 'Docker: Get started', 'https://docs.docker.com/get-started/'),
               ('resmi', 'Docker: Building best practices', 'https://docs.docker.com/build/building/best-practices/')]),
            T('k8s', 'Kubernetes', 'Kubernetes',
              ('Çok sayıda konteyneri yöneten, düşeni yeniden başlatan, yükü dağıtan sistem. Öğrenmesi uzun; '
               'önce Docker oturmalı.',
               'The system that runs many containers, restarts what falls over and spreads the load. A long '
               'learn; Docker should be settled first.'),
              ('Pod, Deployment, Service, Ingress, ConfigMap ve Secret, Helm, kaynak sınırları',
               'Pods, Deployments, Services, Ingress, ConfigMaps and Secrets, Helm, resource limits'),
              ['kubernetes.io', 'github.com/kelseyhightower/kubernetes-the-hard-way', 'learnkube.com/production-best-practices',
               'helm.sh', 'k9scli.io', 'k8syaml.com', 'github.com/ramitsurana/awesome-kubernetes', 'killercoda.com',
               'cncf.io/training/certification',
               ('resmi', 'Kubernetes Basics tutorial', 'https://kubernetes.io/docs/tutorials/kubernetes-basics/')]),
        ]),
        S('Altyapı kodla', 'Infrastructure as code', [
            T('iac', 'Terraform ya da OpenTofu', 'Terraform or OpenTofu',
              ('Sunucuyu, ağı ve veritabanını elle değil dosyayla kurmak: tekrarlanabilir, incelenebilir, geri '
               'alınabilir. OpenTofu, Terraform’un açık kaynak çatalı.',
               'Building servers, networks and databases from files, not by hand: repeatable, reviewable, '
               "reversible. OpenTofu is Terraform's open-source fork."),
              ('Sağlayıcılar, kaynaklar, durum dosyası, modüller, plan ve apply',
               'Providers, resources, state, modules, plan and apply'),
              ['developer.hashicorp.com/terraform', 'opentofu.org', 'github.com/shuaibiyy/awesome-terraform', 'github.com/virtualroot/awesome-opentofu',
               ('kurs', 'HashiCorp: Terraform tutorials', 'https://developer.hashicorp.com/terraform/tutorials'),
               ('resmi', 'OpenTofu: Introduction', 'https://opentofu.org/docs/intro/')]),
            T('ansible', 'Yapılandırma yönetimi', 'Configuration management',
              ('Var olan sunucuların ayarını tek yerden ve aynı biçimde yapmak. Ansible ajansız çalıştığı için '
               'en kolay başlangıç.',
               'Configuring existing servers the same way from one place. Ansible runs without agents, which '
               'makes it the easiest start.'),
              ('Envanter, playbook, rol, değişkenler, idempotency',
               'Inventory, playbooks, roles, variables, idempotency'),
              ['redhat.com/en/ansible-collaborative', 'github.com/ansible-community/awesome-ansible', 'github.com/nix-community/awesome-nix',
               ('resmi', 'Ansible: Getting started', 'https://docs.ansible.com/ansible/latest/getting_started/index.html'),
               ('pratik', 'Ansible: Interactive labs', 'https://www.redhat.com/en/interactive-labs/ansible'),
               ('acik', 'Ansible Galaxy', 'https://galaxy.ansible.com/')],
              kind='oneri'),
            T('bulut', 'Bir bulut sağlayıcı', 'A cloud provider',
              ('Altyapının çoğu artık bulutta. Birini derinlemesine öğrenmek (genelde AWS) ötekilerine geçişi '
               'kolaylaştırır; ücretsiz katmanlar deneme için yeter.',
               'Most infrastructure now lives in the cloud. Learning one in depth (usually AWS) makes the others '
               'easy to pick up; free tiers are enough to experiment.'),
              ('Hesap ve IAM, sanal makine, depolama, sanal ağ (VPC), yönetilen veritabanı, maliyet takibi',
               'Accounts and IAM, virtual machines, storage, virtual networks (VPC), managed databases, cost tracking'),
              ['aws.amazon.com', 'skillbuilder.aws', 'aws.amazon.com/certification', 'learn.microsoft.com/en-us/training',
               'oracle.com/cloud/free', 'hetzner.com', 'cloudflare.com',
               ('kurs', 'Google Cloud Skills Boost', 'https://www.cloudskillsboost.google/'),
               ('makale', 'AWS Well-Architected Framework', 'https://aws.amazon.com/architecture/well-architected/')]),
        ]),
        S('Gözlem ve işletme', 'Observe and operate', [
            T('izleme', 'İzleme ve uyarı', 'Monitoring and alerting',
              ('Bir şey bozulduğunda kullanıcıdan önce senin bilmen. Metrikler (Prometheus), panolar (Grafana) ve '
               'anlamlı uyarılar.',
               'Knowing something broke before users do. Metrics (Prometheus), dashboards (Grafana) and alerts '
               'that mean something.'),
              ('Metrikler, panolar, uyarı kuralları, günlük toplama, izleme (tracing), OpenTelemetry',
               'Metrics, dashboards, alert rules, log aggregation, tracing, OpenTelemetry'),
              ['prometheus.io', 'grafana.com', 'github.com/roaldnefs/awesome-prometheus', 'sentry.io/welcome',
               'github.com/sduff/awesome-splunk', 'brendangregg.com/flamegraphs.html',
               ('resmi', 'OpenTelemetry: What is it?', 'https://opentelemetry.io/docs/what-is-opentelemetry/'),
               ('resmi', 'Grafana Loki', 'https://grafana.com/docs/loki/latest/')]),
            T('proxy-tls', 'Ters vekil ve TLS', 'Reverse proxies and TLS',
              ('Trafiği karşılayan katman: HTTPS, yönlendirme, önbellek, hız sınırı. nginx en yaygını; Caddy ve '
               'Traefik sertifikayı kendisi alır.',
               'The layer that meets the traffic: HTTPS, routing, caching, rate limits. nginx is the most common; '
               'Caddy and Traefik fetch certificates themselves.'),
              ('Sanal sunucu blokları, yük dengeleme, Let’s Encrypt, HSTS, önbellek başlıkları',
               "Server blocks, load balancing, Let's Encrypt, HSTS, cache headers"),
              ['nginx.org/en/docs', 'certbot.eff.org', 'httpd.apache.org/docs', 'ciphersuite.info', 'try.cloudflare.com',
               ('resmi', 'Caddy', 'https://caddyserver.com/docs/'),
               ('resmi', 'Mozilla SSL Configuration Generator', 'https://ssl-config.mozilla.org/')],
              kind='serbest'),
            T('sre', 'GitOps ve SRE', 'GitOps and SRE',
              ('Sistemin istenen durumunu depoda tutup otomatik uygulamak (GitOps, Argo CD) ve güvenilirliği '
               'ölçülebilir hedeflerle yönetmek (SRE).',
               'Keeping the desired state in the repository and applying it automatically (GitOps, Argo CD), and '
               'running reliability against measurable targets (SRE).'),
              ('Argo CD, SLI/SLO, hata bütçesi, olay müdahalesi, suçlamasız olay sonrası incelemesi, kaos testi',
               'Argo CD, SLIs/SLOs, error budgets, incident response, blameless postmortems, chaos testing'),
              ['argoproj.github.io', 'github.com/danluu/post-mortems', 'github.com/chaos-mesh/chaos-mesh',
               'github.com/shano/awesome-backstage',
               ('kitap', 'Google SRE Books', 'https://sre.google/books/'),
               ('resmi', 'OpenGitOps principles', 'https://opengitops.dev/')],
              kind='serbest'),
        ]),
    ],
}


# ----------------------------------------------------------------- security
GUVENLIK = {
    'tr_slug': 'siber-guvenlik', 'en_slug': 'cyber-security',
    'tr': 'Siber Güvenlik', 'en': 'Cyber Security',
    'path': 'guvenlige-giris',
    'intro': ('Güvenliğe girmek isteyen birinin haritası: önce bilgisayar, ağ ve işletim sistemi, sonra güvenlik '
              'kavramları, sonra savunma ya da saldırı tarafında uzmanlaşma ve sertifikalar.',
              'The map for someone who wants into security: computers, networks and operating systems first, '
              'then security concepts, then specialising on the defence or the attack side, and certifications.'),
    'stages': [
        S('BT temelleri', 'IT fundamentals', [
            T('donanim-g', 'Bilgisayar ve işletim sistemi', 'Computers and operating systems',
              ('Neyi koruduğunu bilmeden koruyamazsın. Donanım, işletim sistemi, süreçler ve kullanıcı hakları '
               'her saldırının zeminidir.',
               "You cannot protect what you do not understand. Hardware, operating systems, processes and user "
               'rights are the ground every attack stands on.'),
              ('Donanım parçaları, Windows ve Linux, dosya sistemleri, kullanıcı ve izinler, kayıt defteri',
               'Hardware parts, Windows and Linux, file systems, users and permissions, the registry'),
              ['professormesser.com', 'comptia.org', 'labex.io/linuxjourney', 'linuxcommand.org',
               'learn.microsoft.com/en-us/sysinternals/downloads/autoruns', 'missing.csail.mit.edu',
               ('pratik', 'OverTheWire: Bandit', 'https://overthewire.org/wargames/bandit/'),
               ('resmi', 'Microsoft Learn: Windows security', 'https://learn.microsoft.com/en-us/windows/security/')]),
            T('ag-g', 'Ağlar', 'Networking',
              ('Saldırıların çoğu ağdan gelir ve ağda iz bırakır. OSI modeli, TCP/IP ve bir paketi Wireshark’ta '
               'okuyabilmek şart.',
               'Most attacks come over the network and leave traces there. The OSI model, TCP/IP and reading a '
               'packet in Wireshark are a must.'),
              ('OSI ve TCP/IP, IP ve alt ağ, portlar ve protokoller, DNS, NAT, VPN, paket analizi',
               'OSI and TCP/IP, IP and subnets, ports and protocols, DNS, NAT, VPN, packet analysis'),
              ['netacad.com', 'netacad.com/catalogs/learn/networking?language=tr-tr', 'youtube.com/watch?v=fqbbpa0advs',
               'wireshark.org/#download', 'dnsimple.com/comics/how-dns-works', 'scapy.net', 'professormesser.com',
               ('makale', 'Wireshark User’s Guide', 'https://www.wireshark.org/docs/wsug_html_chunked/'),
               ('pratik', 'Malware-Traffic-Analysis.net exercises', 'https://www.malware-traffic-analysis.net/training-exercises.html')]),
            T('betik-g', 'Betik ve programlama', 'Scripting and programming',
              ('Tekrarlayan işleri otomatikleştirmek, bir istismarı okumak ya da araç yazmak için. Python ve Bash '
               'yeter; PowerShell Windows tarafında.',
               'To automate repeated work, read an exploit or write a tool. Python and Bash are enough; '
               'PowerShell on the Windows side.'),
              ('Python temelleri, Bash betikleri, PowerShell, düzenli ifadeler, HTTP istekleri',
               'Python basics, Bash scripts, PowerShell, regular expressions, HTTP requests'),
              ['python.yazbel.com', 'mywiki.wooledge.org/bashguide', 'learnshell.org', 'github.com/gto76/python-cheatsheet',
               ('resmi', 'PowerShell: Learn', 'https://learn.microsoft.com/en-us/powershell/scripting/learn/ps101/00-introduction'),
               ('kitap', 'Automate the Boring Stuff with Python', 'https://automatetheboringstuff.com/')],
              kind='serbest'),
        ]),
        S('Güvenlik kavramları', 'Security concepts', [
            T('kavram', 'Temel kavramlar ve tehditler', 'Core concepts and threats',
              ('Gizlilik, bütünlük, erişilebilirlik; tehdit, zafiyet, risk. Kötü amaçlı yazılım türleri ve sosyal '
               'mühendislik bu dilin parçası.',
               'Confidentiality, integrity, availability; threat, vulnerability, risk. Malware types and social '
               'engineering are part of this vocabulary.'),
              ('CIA üçlüsü, risk, tehdit modelleme, kötü amaçlı yazılım, kimlik avı, MITRE ATT&CK',
               'The CIA triad, risk, threat modelling, malware, phishing, MITRE ATT&CK'),
              ['github.com/lunizz/siber-guvenlik-sss', 'teachyourselfinfosec.com', 'sibervatan.org', 'youtube.com/@kemalbicakci',
               'owasp.org/projects/threat-dragon', 'github.com/farhanashrafdev/90daysofcybersecurity',
               ('resmi', 'MITRE ATT&CK', 'https://attack.mitre.org/'),
               ('resmi', 'NIST Cybersecurity Framework', 'https://www.nist.gov/cyberframework'),
               ('kurs', 'Cisco: Introduction to Cybersecurity', 'https://www.netacad.com/courses/introduction-to-cybersecurity')]),
            T('kripto', 'Kriptografi', 'Cryptography',
              ('Şifreleme, özetleme ve imza; HTTPS’ten parola saklamaya her şeyin altında. Matematiğini değil, '
               'doğru kullanımını bilmek önce gelir.',
               'Encryption, hashing and signatures sit under everything from HTTPS to password storage. Knowing '
               'how to use them correctly comes before the maths.'),
              ('Simetrik ve asimetrik şifreleme, özet işlevleri, dijital imza, sertifikalar ve PKI, TLS',
               'Symmetric and asymmetric encryption, hash functions, digital signatures, certificates and PKI, TLS'),
              ['cryptopals.com', 'nist.gov/cryptography', 'cryptologie.net', 'dnsimple.com/comics/how-https-works', 'ciphersuite.info',
               'gchq.github.io/cyberchef', 'jamielinux.com/docs/openssl-certificate-authority',
               'github.com/pfarb/awesome-crypto-papers',
               ('kitap', 'Crypto 101', 'https://www.crypto101.io/')]),
            T('iam', 'Kimlik ve erişim yönetimi', 'Identity and access management',
              ('Saldırganın en sevdiği kapı çalınmış bir hesap. Güçlü parola, çok aşamalı doğrulama ve en az '
               'yetki ilkesi en ucuz savunma.',
               'The attacker’s favourite door is a stolen account. Strong passwords, multi-factor authentication '
               'and least privilege are the cheapest defence.'),
              ('Kimlik doğrulama ve yetkilendirme, MFA, en az yetki, SSO, parola yöneticileri, Active Directory',
               'Authentication and authorisation, MFA, least privilege, SSO, password managers, Active Directory'),
              ['bitwarden.com', 'keepass.info', 'haveibeenpwned.com', 'security.org/how-secure-is-my-password',
               'identitymanagementinstitute.org', 'privacyguides.org/en',
               ('resmi', 'CISA: More than a password', 'https://www.cisa.gov/MFA'),
               ('resmi', 'NIST SP 800-63B: Digital Identity Guidelines', 'https://pages.nist.gov/800-63-4/sp800-63b.html')]),
        ]),
        S('Uzmanlaşma', 'Specialise', [
            T('web-g', 'Web uygulaması güvenliği', 'Web application security',
              ('İnternetteki saldırıların büyük kısmı web uygulamasına. OWASP Top 10’u bir laboratuvarda kendin '
               'istismar ederek öğrenmek en kalıcı yol.',
               'Much of the attack traffic on the internet targets web applications. Learning the OWASP Top 10 by '
               'exploiting it yourself in a lab sticks best.'),
              ('OWASP Top 10, XSS, SQL enjeksiyonu, SSRF, kimlik doğrulama hataları, Burp Suite',
               'OWASP Top 10, XSS, SQL injection, SSRF, authentication flaws, Burp Suite'),
              ['portswigger.net/web-security', 'cheatsheetseries.owasp.org', 'github.com/owasp/wstg', 'owasp.org/www-project-juice-shop',
               'hacksplaining.com', 'google-gruyere.appspot.com', 'ginandjuice.shop', 'pentesterlab.com', 'hacker101.com',
               'github.com/swisskyrepo/payloadsallthethings',
               ('resmi', 'OWASP Top 10', 'https://owasp.org/www-project-top-ten/')]),
            T('mavi', 'Savunma (mavi takım)', 'Defence (blue team)',
              ('Saldırıyı fark etmek ve durdurmak: günlükleri okumak, uyarıları ayıklamak, olaya müdahale. İşe '
               'girişte en çok ilan bu tarafta (SOC analisti).',
               'Spotting an attack and stopping it: reading logs, triaging alerts, responding to incidents. Most '
               'entry-level jobs are on this side (SOC analyst).'),
              ('SOC, SIEM, günlük analizi, EDR, olay müdahalesi, tehdit istihbaratı, adli bilişim temelleri',
               'SOC, SIEM, log analysis, EDR, incident response, threat intelligence, forensics basics'),
              ['github.com/fabacab/awesome-cybersecurity-blueteam', 'sans.org/blog/the-ultimate-list-of-sans-cheat-sheets',
               'github.com/mthcht/threatintel-reports', 'osquery.io', 'github.com/sduff/awesome-splunk', 'urlscan.io',
               'tweetfeed.live', 'elastic.co/elasticsearch',
               ('pratik', 'LetsDefend', 'https://letsdefend.io/'),
               ('pratik', 'CyberDefenders', 'https://cyberdefenders.org/'),
               ('resmi', 'Wazuh documentation', 'https://documentation.wazuh.com/current/getting-started/index.html')]),
            T('kirmizi', 'Saldırı (kırmızı takım, sızma testi)', 'Offence (red team, penetration testing)',
              ('İzinli olarak sistemlere saldırıp zayıflığı raporlamak. Keşif, istismar, yetki yükseltme ve rapor '
               'yazmak; rapor, işin yarısı.',
               'Attacking systems with permission and reporting the weaknesses. Recon, exploitation, privilege '
               'escalation and report writing; the report is half the job.'),
              ('Keşif ve tarama (Nmap), istismar, yetki yükseltme, Active Directory saldırıları, raporlama',
               'Recon and scanning (Nmap), exploitation, privilege escalation, Active Directory attacks, reporting'),
              ['hacktricks.wiki', 'gtfobins.org', 'exploit-db.com', 'github.com/0xsyr0/oscp', 'academy.hackthebox.com',
               'tcm-sec.com', 'vulnhub.com', 'github.com/vulhub/vulhub',
               ('resmi', 'Nmap Reference Guide', 'https://nmap.org/book/man.html'),
               ('resmi', 'Kali Linux Documentation', 'https://www.kali.org/docs/')],
              kind='alt'),
            T('osint', 'OSINT', 'OSINT',
              ('Açık kaynaklardan bilgi toplamak: bir kurumun saldırı yüzeyini ya da bir kimlik avının izini '
               'sürmek. Hem saldırıda hem savunmada işe yarar.',
               "Gathering information from open sources: mapping an organisation's attack surface or tracing a "
               'phishing campaign. Useful in attack and defence alike.'),
              ('Arama operatörleri, alan adı ve DNS kayıtları, Shodan, sosyal medya, meta veri',
               'Search operators, domain and DNS records, Shodan, social media, metadata'),
              ['osintframework.com', 'github.com/jivoi/awesome-osint', 'start.me/p/dpypmz/the-ultimate-osint-collection',
               'shodan.io', 'dnsdumpster.com', 'viewdns.info', 'github.com/redhuntlabs/awesome-asset-discovery',
               'github.com/offciercia/non-typical-osint-guide'],
              kind='serbest'),
        ]),
        S('Yaparak öğren', 'Learn by doing', [
            T('ctf', 'Laboratuvarlar ve CTF', 'Labs and CTFs',
              ('Güvenlik, okuyarak değil yaparak öğrenilir. Yönlendirmeli odalarla başla, sonra kendi başına '
               'makineler ve yarışmalar.',
               'Security is learned by doing, not reading. Start with guided rooms, then machines on your own '
               'and competitions.'),
              ('Yönlendirmeli laboratuvarlar, savaş oyunları, CTF kategorileri (web, kripto, tersine mühendislik, pwn)',
               'Guided labs, wargames, CTF categories (web, crypto, reversing, pwn)'),
              ['tryhackme.com', 'hackthebox.com', 'overthewire.org/wargames', 'picoctf.org', 'pwn.college', 'root-me.org',
               'ctftime.org', 'trailofbits.github.io/ctf', 'github.com/apsdehal/awesome-ctf', 'labex.io/learn/cybersecurity',
               'crackmes.one']),
            T('sertifika', 'Sertifikalar ve kariyer', 'Certifications and career',
              ('İlk işte sertifika kapıyı açar: giriş için Security+, sonra tarafına göre OSCP ya da mavi takım '
               'sertifikaları. Hepsini almak değil, hedefe uyanı seçmek önemli.',
               'For a first job a certification opens the door: Security+ to start, then OSCP or a blue team '
               'certificate depending on your side. The point is to pick what fits the goal, not to collect.'),
              ('CompTIA Security+, CySA+, OSCP, eJPT, CEH, CISSP; özgeçmiş ve portfolyo',
               'CompTIA Security+, CySA+, OSCP, eJPT, CEH, CISSP; résumé and portfolio'),
              ['pauljerimy.com/security-certification-roadmap', 'comptia.org', 'professormesser.com', 'offsec.com',
               'ine.com/security', 'isc2.org', 'giac.org', 'eccouncil.org', 'sans.org', 'btkakademi.gov.tr'],
              kind='serbest'),
            T('devsecops', 'Gizlilik ve DevSecOps', 'Privacy and DevSecOps',
              ('Güvenliği sona değil başa koymak: kod yazılırken taramak, bağımlılıkları denetlemek, gizli '
               'anahtarları sızdırmamak. Kişisel gizlilik de aynı alışkanlıktan doğar.',
               'Putting security at the start, not the end: scanning while code is written, auditing dependencies, '
               'never leaking secrets. Personal privacy grows from the same habit.'),
              ('Statik ve dinamik analiz, bağımlılık taraması, gizli anahtar taraması, konteyner güvenliği, KVKK ve GDPR',
               'Static and dynamic analysis, dependency scanning, secret scanning, container security, GDPR'),
              ['github.com/owasp/asvs', 'mas.owasp.org/mastg', 'privacyguides.org/en', 'github.com/trickest/cve',
               'github.com/drduh/macos-security-and-privacy-guide',
               ('resmi', 'OWASP DevSecOps Guideline', 'https://owasp.org/www-project-devsecops-guideline/'),
               ('acik', 'Trivy', 'https://trivy.dev/'),
               'kvkk.gov.tr'],
              kind='serbest'),
        ]),
    ],
}


# -------------------------------------------------------- sysadmin / network
SISTEM_AG = {
    'tr_slug': 'sistem-ve-ag', 'en_slug': 'sysadmin-network',
    'tr': 'Sistem ve Ağ Yöneticisi', 'en': 'Systems and Network Administrator',
    'path': None,
    'intro': ('Bir kurumun bilgisayarlarını, sunucularını ve ağını ayakta tutan birinin haritası: donanım ve '
              'destek, işletim sistemleri, ağ, kimlik ve dizin hizmetleri, sanallaştırma, yedek ve güvenlik.',
              "The map for someone who keeps an organisation's computers, servers and network running: hardware "
              'and support, operating systems, networking, identity and directory services, virtualisation, '
              'backups and security.'),
    'stages': [
        S('Destek temeli', 'Support foundation', [
            T('donanim-s', 'Donanım ve sorun giderme', 'Hardware and troubleshooting',
              ('Mesleğe çoğu zaman yardım masasından girilir. Bir bilgisayarı parçalarına ayırabilmek ve bir '
               'arızayı adım adım daraltabilmek her sonraki işin temeli.',
               'The trade is often entered at the help desk. Taking a computer apart and narrowing a fault step '
               'by step is the base of every later job.'),
              ('Parçalar, BIOS/UEFI, önyükleme, disk ve bellek testleri, sürücüler, sorun giderme yöntemi',
               'Parts, BIOS/UEFI, booting, disk and memory tests, drivers, a troubleshooting method'),
              ['professormesser.com', 'comptia.org', 'hirensbootcd.org', 'rufus.ie/en', 'disk-image.com/index.html',
               'servicedesk-simulator.com',
               ('resmi', 'CompTIA A+ exam objectives', 'https://www.comptia.org/certifications/a'),
               ('makale', 'CompTIA troubleshooting methodology',
                'https://www.comptia.org/blog/troubleshooting-methodology')]),
            T('destek', 'Yardım masası ve ITIL', 'Help desk and ITIL',
              ('Kayıt açmak, önceliklendirmek, çözümü belgelemek. ITIL, bu işin ortak dilini veren çerçeve; '
               'büyük kurumlarda iş ilanlarında sık geçer.',
               'Logging tickets, prioritising, documenting the fix. ITIL gives this work a shared vocabulary and '
               'turns up often in job adverts at large organisations.'),
              ('Kayıt yönetimi, SLA, bilgi bankası, olay ve sorun yönetimi, değişiklik yönetimi',
               'Ticket management, SLAs, knowledge base, incident and problem management, change management'),
              ['servicedesk-simulator.com', 'cozumpark.com',
               ('resmi', 'AXELOS: ITIL 4', 'https://www.axelos.com/certifications/itil-service-management'),
               ('acik', 'osTicket', 'https://osticket.com/'),
               ('makale', 'Atlassian: ITIL', 'https://www.atlassian.com/itsm/itil')],
              kind='serbest'),
        ]),
        S('İşletim sistemleri', 'Operating systems', [
            T('windows-s', 'Windows ve Windows Server', 'Windows and Windows Server',
              ('Kurumların masaüstü ve dizin hizmetleri çoğunlukla Windows üzerinde. Kurulum, güncelleme, '
               'kullanıcılar, paylaşım ve olay günlükleri.',
               'Most organisations run their desktops and directory services on Windows. Installation, updates, '
               'users, shares and event logs.'),
              ('Kurulum ve imaj alma, güncelleme, NTFS izinleri, paylaşımlar, Olay Görüntüleyici, Sysinternals',
               'Installation and imaging, updates, NTFS permissions, shares, Event Viewer, Sysinternals'),
              ['learn.microsoft.com/en-us/training', 'learn.microsoft.com/en-us/sysinternals/downloads/autoruns',
               'cozumpark.com', 'github.com/0pandadev/awesome-windows', 'learn.microsoft.com/en-us/windows/powertoys',
               ('resmi', 'Windows Server documentation', 'https://learn.microsoft.com/en-us/windows-server/'),
               ('resmi', 'Sysinternals Suite', 'https://learn.microsoft.com/en-us/sysinternals/')]),
            T('linux-s', 'Linux sunucu', 'Linux servers',
              ('Web sunucuları, ağ cihazları ve bulutun çoğu Linux. Servisleri yönetmek, güncelleme ve günlük '
               'okumak burada öğrenilir.',
               'Web servers, network gear and most of the cloud run Linux. Managing services, updating and '
               'reading logs are learned here.'),
              ('Paket yönetimi, systemd, kullanıcılar, SSH, güvenlik duvarı (ufw, firewalld), günlükler, cron',
               'Package management, systemd, users, SSH, firewalls (ufw, firewalld), logs, cron'),
              ['labex.io/linuxjourney', 'linuxcommand.org', 'ryanstutorials.net/linuxtutorial', 'wiki.ubuntu-tr.net/index.php?title=anasayfa',
               'lpi.org', 'redhat.com/en/services/certifications', 'tldr.sh',
               ('resmi', 'Ubuntu Server documentation', 'https://documentation.ubuntu.com/server/'),
               ('kitap', 'The Linux Command Line (William Shotts)', 'https://linuxcommand.org/tlcl.php')]),
            T('otomasyon-s', 'PowerShell ve Bash ile otomasyon', 'Automating with PowerShell and Bash',
              ('Yüz bilgisayarda aynı işi elle yapmamak. PowerShell Windows’u, Bash Linux’u yönetir; ikisi de '
               'iş ilanlarında aranır.',
               'Not doing the same job by hand on a hundred machines. PowerShell runs Windows, Bash runs Linux; '
               'both are asked for in job adverts.'),
              ('PowerShell cmdlet ve boru hattı, uzaktan yönetim, Bash betikleri, zamanlanmış görevler',
               'PowerShell cmdlets and pipeline, remoting, Bash scripts, scheduled tasks'),
              ['mywiki.wooledge.org/bashguide', 'guide.bash.academy', 'shellcheck.net', 'redhat.com/en/ansible-collaborative',
               ('resmi', 'PowerShell 101', 'https://learn.microsoft.com/en-us/powershell/scripting/learn/ps101/00-introduction'),
               ('acik', 'PowerShell (source and releases)', 'https://github.com/PowerShell/PowerShell')]),
        ]),
        S('Ağ', 'Networking', [
            T('osi', 'OSI, TCP/IP ve adresleme', 'OSI, TCP/IP and addressing',
              ('Ağın dili. Katmanları, IP adreslemeyi ve alt ağ hesaplamayı ezbere bilmek, her arızayı doğru '
               'katmanda aramayı sağlar.',
               "The network's language. Knowing the layers, IP addressing and subnetting cold lets you look for "
               'every fault at the right layer.'),
              ('OSI ve TCP/IP modelleri, IPv4 ve IPv6, alt ağ ve CIDR, TCP ve UDP, portlar, ARP',
               'OSI and TCP/IP models, IPv4 and IPv6, subnets and CIDR, TCP and UDP, ports, ARP'),
              ['netacad.com', 'netacad.com/catalogs/learn/networking?language=tr-tr', 'youtube.com/watch?v=fqbbpa0advs',
               'professormesser.com', 'wireshark.org/#download',
               ('pratik', 'subnettingpractice.com', 'https://subnettingpractice.com/'),
               ('kurs', 'Jeremy’s IT Lab: CCNA course', 'https://www.youtube.com/@JeremysITLab')]),
            T('dns-dhcp', 'DNS ve DHCP', 'DNS and DHCP',
              ('Ağdaki her cihaz adresini DHCP’den, her ad çözümünü DNS’ten alır. “İnternet yok” şikâyetlerinin '
               'büyük kısmı bu ikisinden çıkar.',
               'Every device gets its address from DHCP and every name from DNS. A large share of "the internet '
               'is down" complaints come from these two.'),
              ('DHCP kiralama ve rezervasyon, DNS kayıt türleri, ileri ve geri bölge, önbellek, e-posta kayıtları',
               'DHCP leases and reservations, DNS record types, forward and reverse zones, caching, mail records'),
              ['dnsimple.com/comics/how-dns-works', 'intodns.com', 'mxtoolbox.com/supertool.aspx', 'zonemaster.se/en', 'lookup.icann.org/en',
               'pi-hole.net', 'adguard.com/en/adguard-home/overview.html',
               ('makale', 'Cloudflare: DNS record types', 'https://www.cloudflare.com/learning/dns/dns-records/')]),
            T('anahtar', 'Anahtarlama, yönlendirme ve VLAN', 'Switching, routing and VLANs',
              ('Ağı bölmek ve bölümler arasında trafiği yönetmek. Cisco komut satırı sektörün ortak dili; Packet '
               'Tracer ile ücretsiz denenir.',
               "Dividing the network and steering traffic between the parts. Cisco's command line is the trade's "
               'common tongue; Packet Tracer lets you try it free.'),
              ('VLAN ve trunk, STP, statik ve dinamik yönlendirme (OSPF), NAT, ACL',
               'VLANs and trunks, STP, static and dynamic routing (OSPF), NAT, ACLs'),
              ['netacad.com/resources/lab-downloads?courselang=en-us', 'netacad.com',
               'cisco.com/site/us/en/learn/training-certifications', 'networking-training.hpe.com/content/user_activity_info.aspx?id=juniper-certification-program-home',
               'firewall.cx/cisco/cisco-switches/cisco-switches-sg500-52p.html',
               ('resmi', 'Cisco CCNA', 'https://www.cisco.com/site/us/en/learn/training-certifications/certifications/enterprise/ccna/index.html'),
               ('acik', 'GNS3', 'https://www.gns3.com/')]),
            T('kablosuz', 'Kablosuz ağ ve uzaktan erişim', 'Wireless and remote access',
              ('Ofis Wi-Fi’ı ve evden çalışanlar için güvenli bağlantı. Kanal planı, WPA3 ve VPN, günlük işin '
               'parçası.',
               'Office Wi-Fi and secure connections for people working from home. Channel planning, WPA3 and '
               'VPNs are part of the daily job.'),
              ('Wi-Fi standartları, kanal ve kapsama, WPA2/WPA3, VPN (WireGuard, OpenVPN), uzak masaüstü',
               'Wi-Fi standards, channels and coverage, WPA2/WPA3, VPNs (WireGuard, OpenVPN), remote desktop'),
              ['tailscale.com', 'openvpn.net', 'tightvnc.com', 'openspeedtest.com', 'canyouseeme.org',
               ('resmi', 'WireGuard', 'https://www.wireguard.com/quickstart/'),
               ('makale', 'Wi-Fi Alliance: Security', 'https://www.wi-fi.org/discover-wi-fi/security')],
              kind='serbest'),
        ]),
        S('Kurum altyapısı', 'Enterprise infrastructure', [
            T('ad', 'Active Directory ve grup ilkesi', 'Active Directory and Group Policy',
              ('Kurumlarda kullanıcıların, bilgisayarların ve izinlerin tek merkezi. Hesap açmak, grup ilkesiyle '
               'ayar dağıtmak ve yetkileri düzenlemek en sık iş.',
               'The single centre for users, computers and permissions in organisations. Creating accounts, pushing '
               'settings by Group Policy and arranging rights are the most common jobs.'),
              ('Etki alanı, OU, kullanıcı ve gruplar, GPO, Kerberos, Entra ID (Azure AD)',
               'Domains, OUs, users and groups, GPOs, Kerberos, Entra ID (Azure AD)'),
              ['cozumpark.com', 'learn.microsoft.com/en-us/training',
               ('resmi', 'Microsoft: Active Directory Domain Services overview',
                'https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview'),
               ('resmi', 'Microsoft: Group Policy overview',
                'https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview'),
               ('kurs', 'Microsoft Learn: Entra ID fundamentals', 'https://learn.microsoft.com/en-us/training/paths/describe-capabilities-of-microsoft-identity-access/')]),
            T('sanal', 'Sanallaştırma', 'Virtualisation',
              ('Bir fiziksel sunucuda birçok sanal makine. Ev laboratuvarı kurmak da bununla başlar.',
               'Many virtual machines on one physical server. Building a home lab starts here too.'),
              ('Hipervizör türleri, sanal makine, anlık görüntü, sanal ağ, Proxmox, Hyper-V, VMware',
               'Hypervisor types, virtual machines, snapshots, virtual networks, Proxmox, Hyper-V, VMware'),
              ['geek-cookbook.funkypenguin.co.nz', 'github.com/mikeroyal/self-hosting-guide', 'portainer.io',
               ('resmi', 'Proxmox VE documentation', 'https://pve.proxmox.com/pve-docs/'),
               ('resmi', 'VirtualBox manual', 'https://www.virtualbox.org/manual/'),
               ('resmi', 'Microsoft: Hyper-V overview', 'https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/hyper-v-overview')]),
            T('yedek', 'Yedekleme ve kurtarma', 'Backup and recovery',
              ('Yedek, geri yüklenebildiği kadar yedektir. 3-2-1 kuralı ve düzenli geri yükleme denemesi, '
               'fidye yazılımına karşı son savunma.',
               'A backup is only as good as its restore. The 3-2-1 rule and regular restore tests are the last '
               'defence against ransomware.'),
              ('3-2-1 kuralı, tam ve artımlı yedek, anlık görüntü, felaket kurtarma planı, RPO ve RTO',
               '3-2-1 rule, full and incremental backups, snapshots, disaster recovery plans, RPO and RTO'),
              ['syncthing.net', 'nextcloud.com', 'disk-image.com/index.html', 'drii.org',
               ('acik', 'restic', 'https://restic.readthedocs.io/en/stable/'),
               ('acik', 'BorgBackup', 'https://borgbackup.readthedocs.io/en/stable/'),
               ('resmi', 'CISA: Ransomware guide', 'https://www.cisa.gov/stopransomware/ransomware-guide')]),
        ]),
        S('Güvenli ve gözlenen', 'Secure and observed', [
            T('duvar', 'Güvenlik duvarı ve sıkılaştırma', 'Firewalls and hardening',
              ('Gereksiz her açık kapıyı kapatmak. Güvenlik duvarı kuralları, güncelleme düzeni ve CIS '
               'kıyaslamaları kurumun ilk savunma hattı.',
               "Closing every door that need not be open. Firewall rules, a patch routine and CIS benchmarks are "
               'the first line of defence.'),
              ('Güvenlik duvarı kuralları, yama yönetimi, en az yetki, CIS kıyaslamaları, uç nokta koruması',
               'Firewall rules, patch management, least privilege, CIS benchmarks, endpoint protection'),
              ['training.fortinet.com', 'paloaltonetworks.com/services/education', 'training-certifications.checkpoint.com',
               'osquery.io', 'cheatsheetseries.owasp.org',
               ('resmi', 'CIS Benchmarks', 'https://www.cisecurity.org/cis-benchmarks'),
               ('acik', 'OPNsense', 'https://docs.opnsense.org/'),
               ('acik', 'pfSense documentation', 'https://docs.netgate.com/pfsense/en/latest/')]),
            T('izleme-s', 'İzleme', 'Monitoring',
              ('Diskin dolduğunu ya da bir anahtarın düştüğünü kullanıcıdan önce bilmek. Zabbix kurumlarda, '
               'Prometheus ve Grafana yeni kurulumlarda yaygın.',
               'Knowing a disk is full or a switch went down before users do. Zabbix is common in organisations, '
               'Prometheus and Grafana in newer setups.'),
              ('SNMP, metrikler, uyarılar, merkezi günlük, çalışma süresi izleme',
               'SNMP, metrics, alerts, central logging, uptime monitoring'),
              ['prometheus.io', 'grafana.com', 'ntop.org', 'github.com/gyulyvgc/sniffnet', 'atlas.ripe.net',
               ('resmi', 'Zabbix documentation', 'https://www.zabbix.com/documentation/current/en/manual'),
               ('acik', 'Uptime Kuma', 'https://github.com/louislam/uptime-kuma')],
              kind='serbest'),
            T('sertifika-s', 'Sertifikalar', 'Certifications',
              ('Bu alanda sertifika iş bulmada gerçekten işe yarar: A+ ve Network+ girişte, CCNA ağda, Microsoft '
               've Red Hat sertifikaları sistem tarafında.',
               'Certifications genuinely help here: A+ and Network+ at entry, CCNA for networking, Microsoft and '
               'Red Hat certificates on the systems side.'),
              ('CompTIA A+, Network+, Security+, CCNA, Microsoft Azure Administrator, RHCSA, LPIC',
               'CompTIA A+, Network+, Security+, CCNA, Microsoft Azure Administrator, RHCSA, LPIC'),
              ['comptia.org', 'professormesser.com', 'cisco.com/site/us/en/learn/training-certifications',
               'redhat.com/en/services/certifications', 'lpi.org', 'aws.amazon.com/certification', 'netacad.com',
               'btkakademi.gov.tr',
               ('resmi', 'Microsoft Credentials', 'https://learn.microsoft.com/en-us/credentials/')],
              kind='serbest'),
        ]),
    ],
}


# ---------------------------------------------------------------- AI engineer
YZ = {
    'tr_slug': 'yapay-zeka-muhendisi', 'en_slug': 'ai-engineer',
    'tr': 'Yapay Zekâ Mühendisi', 'en': 'AI Engineer',
    'path': 'ml-muhendisi',
    'intro': ('Dil modellerini kullanarak ürün yapan birinin haritası: Python ve makine öğrenmesinin temeli, '
              'modelleri API ya da yerelde çalıştırmak, RAG ve ajanlar, sonra değerlendirme, güvenlik ve sunum.',
              'The map for someone who builds products on language models: Python and machine-learning basics, '
              'running models over an API or locally, RAG and agents, then evaluation, safety and serving.'),
    'stages': [
        S('Temel', 'Foundations', [
            T('python-y', 'Python', 'Python',
              ('Yapay zekâ ekosisteminin ortak dili. Veri yapıları, sanal ortam, HTTP istekleri ve async yazabilmek '
               'yeter; derin bilgisayar bilimi şart değil.',
               "The common language of the AI ecosystem. Data structures, virtual environments, HTTP requests and "
               'async are enough; deep computer science is not required.'),
              ('Veri yapıları, sanal ortam ve uv, requests/httpx, async, Jupyter, tür ipuçları',
               'Data structures, virtual environments and uv, requests/httpx, async, Jupyter, type hints'),
              ['python.yazbel.com', 'docs.astral.sh/uv', 'snakify.org/en', 'github.com/gto76/python-cheatsheet',
               'colab.research.google.com', 'github.com/markusschanta/awesome-jupyter', 'github.com/timofurrer/awesome-asyncio',
               ('resmi', 'The Python Tutorial', 'https://docs.python.org/3/tutorial/')]),
            T('matematik', 'Matematik sezgisi', 'Mathematical intuition',
              ('Model eğitmeyecek biri için bile vektör, matris ve olasılık sezgisi, gömmelerin ve modellerin ne '
               'yaptığını anlamayı kolaylaştırır.',
               'Even for someone who will not train models, an intuition for vectors, matrices and probability '
               'makes embeddings and models easier to understand.'),
              ('Vektörler ve matrisler, nokta çarpımı ve benzerlik, olasılık, türev ve gradyan',
               'Vectors and matrices, dot product and similarity, probability, derivatives and gradients'),
              ['3blue1brown.com', 'khanacademy.org/math', 'cs229.stanford.edu/section/cs229-linalg.pdf',
               'ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-fall-2010',
               ('kitap', 'Mathematics for Machine Learning', 'https://mml-book.github.io/'),
               ('video', '3Blue1Brown: Neural networks', 'https://www.3blue1brown.com/topics/neural-networks')],
              kind='serbest'),
            T('ml', 'Makine öğrenmesinin temeli', 'Machine-learning basics',
              ('Eğitim, doğrulama, aşırı öğrenme ve değerlendirme gibi kavramlar, dil modelleriyle çalışırken de '
               'karşına çıkar. Kısa bir giriş kursu yeter.',
               'Ideas like training, validation, overfitting and evaluation come up when working with language '
               'models too. A short introductory course is enough.'),
              ('Denetimli öğrenme, eğitim ve test kümesi, kayıp, aşırı öğrenme, sinir ağları, scikit-learn',
               'Supervised learning, train and test sets, loss, overfitting, neural networks, scikit-learn'),
              ['developers.google.com/machine-learning/crash-course', 'kaggle.com/learn', 'course.fast.ai', 'elementsofai.com',
               'deeplearning.ai', 'scikit-learn.org/stable', 'github.com/mrdbourke/zero-to-mastery-ml', 'btkakademi.gov.tr',
               ('kitap', 'Dive into Deep Learning', 'https://d2l.ai/')]),
        ]),
        S('Modellerle çalışmak', 'Working with models', [
            T('llm', 'Dil modelleri nasıl çalışır', 'How language models work',
              ('Token, bağlam penceresi, sıcaklık ve halüsinasyon: modelin neyi iyi yapıp nerede yanıldığını '
               'bilmek, onu doğru işe koymanın ön koşulu.',
               'Tokens, the context window, temperature and hallucination: knowing what a model does well and '
               'where it slips is the precondition for putting it to the right job.'),
              ('Tokenleştirme, transformer ve dikkat, bağlam penceresi, örnekleme ayarları, halüsinasyon',
               'Tokenisation, transformers and attention, context windows, sampling settings, hallucination'),
              ['github.com/rasbt/llms-from-scratch', 'github.com/fareedkhan-dev/train-llm-from-scratch', 'huggingface.co',
               'arena.ai', 'artificialanalysis.ai',
               ('video', 'Andrej Karpathy: Intro to Large Language Models', 'https://www.youtube.com/watch?v=zjkBMFhNj_g'),
               ('makale', 'The Illustrated Transformer', 'https://jalammar.github.io/illustrated-transformer/'),
               ('kurs', 'Hugging Face: LLM Course', 'https://huggingface.co/learn/llm-course/chapter1/1')]),
            T('api', 'Model API’leri', 'Model APIs',
              ('Bir modeli koddan çağırmak: mesajlar, sistem talimatı, akış, yapılandırılmış çıktı ve araç '
               'çağırma. Sağlayıcıların belgeleri en iyi öğretmen.',
               "Calling a model from code: messages, the system prompt, streaming, structured output and tool "
               "calling. The providers' own docs are the best teachers."),
              ('Sohbet mesajları, akış, JSON ve şema çıktısı, araç çağırma, hız sınırı ve maliyet',
               'Chat messages, streaming, JSON and schema output, tool calling, rate limits and cost'),
              ['developers.openai.com/api/docs', 'platform.openai.com', 'aistudio.google.com/docs', 'aistudio.google.com', 'openrouter.ai',
               'groq.com', 'github.com/open-free-llm-api/awesome-freellm-apis', 'pydantic.dev/docs/ai/overview',
               ('resmi', 'Claude Docs', 'https://docs.claude.com/en/docs/intro'),
               ('acik', 'Anthropic Cookbook', 'https://github.com/anthropics/anthropic-cookbook')]),
            T('yerel', 'Yerel ve açık modeller', 'Local and open models',
              ('Modeli kendi makinende çalıştırmak: veri dışarı çıkmaz, çağrı başına ücret yoktur. Ollama ve LM '
               'Studio ile birkaç dakikada başlanır.',
               'Running the model on your own machine: data never leaves, and there is no per-call fee. Ollama and '
               'LM Studio get you going in minutes.'),
              ('Açık ağırlıklı modeller, nicemleme (GGUF), donanım gereksinimi, OpenAI uyumlu yerel sunucu',
               'Open-weight models, quantisation (GGUF), hardware needs, OpenAI-compatible local servers'),
              ['ollama.com', 'lmstudio.ai', 'jan.ai', 'openwebui.com', 'huggingface.co/open-llm-leaderboard', 'huggingface.co/meta-llama',
               'mistral.ai',
               ('acik', 'llama.cpp', 'https://github.com/ggml-org/llama.cpp')],
              kind='serbest'),
        ]),
        S('Uygulama kurmak', 'Building applications', [
            T('prompt', 'İstem mühendisliği', 'Prompt engineering',
              ('Modelden istediğini almak çoğu zaman doğru talimat yazmaktır: açık görev, örnekler, adım adım '
               'düşündürme ve çıktı biçimi.',
               'Getting what you want from a model is often a matter of writing the right instruction: a clear task, '
               'examples, step-by-step reasoning and an output format.'),
              ('Sıfır ve az örnekli istem, düşünce zinciri, rol ve sistem talimatı, çıktı biçimi, istem testi',
               'Zero- and few-shot prompting, chain of thought, roles and system prompts, output formats, prompt testing'),
              ['promptingguide.ai', 'promptfoo.dev', 'dspy.ai', 'promptlayer.com',
               ('resmi', 'Claude Docs: Prompt engineering overview',
                'https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview'),
               ('resmi', 'OpenAI: Prompt engineering guide', 'https://platform.openai.com/docs/guides/prompt-engineering'),
               ('kurs', 'Anthropic: Prompt engineering interactive tutorial',
                'https://github.com/anthropics/prompt-eng-interactive-tutorial')]),
            T('gomme', 'Gömmeler ve vektör veritabanları', 'Embeddings and vector databases',
              ('Metni anlamına göre aranabilir sayılara çevirmek. Anlamsal arama, öneri ve RAG’ın ortak zemini.',
               'Turning text into numbers that can be searched by meaning. The shared ground of semantic search, '
               'recommendations and RAG.'),
              ('Gömme modelleri, kosinüs benzerliği, vektör indeksleri (HNSW), parçalama, karma arama',
               'Embedding models, cosine similarity, vector indexes (HNSW), chunking, hybrid search'),
              ['sbert.net', 'platform.openai.com/docs/guides/embeddings', 'trychroma.com', 'qdrant.tech', 'github.com/pgvector/pgvector',
               'weaviate.io', 'milvus.io', 'pinecone.io', 'huggingface.co/baai',
               ('resmi', 'MTEB leaderboard', 'https://huggingface.co/spaces/mteb/leaderboard')]),
            T('rag', 'RAG (getirme destekli üretim)', 'RAG (retrieval-augmented generation)',
              ('Modele kendi belgelerinden ilgili parçaları verip yanıtı onlara dayandırmak. Kurumsal yapay zekâ '
               'projelerinin çoğu bu kalıp.',
               'Giving the model the relevant pieces of your own documents and grounding its answer in them. Most '
               'enterprise AI projects follow this pattern.'),
              ('Belge yükleme ve parçalama, getirme, yeniden sıralama, kaynak gösterme, GraphRAG',
               'Loading and chunking documents, retrieval, reranking, citing sources, GraphRAG'),
              ['llamaindex.ai', 'haystack.deepset.ai', 'langchain.com', 'unstructured.io', 'microsoft.github.io/graphrag',
               'github.com/harpribot/awesome-information-retrieval', 'jina.ai',
               ('makale', 'Anthropic: Contextual Retrieval', 'https://www.anthropic.com/news/contextual-retrieval'),
               ('kurs', 'DeepLearning.AI: Retrieval Augmented Generation',
                'https://www.deeplearning.ai/courses/retrieval-augmented-generation-rag/')]),
            T('ajan', 'Ajanlar, araç kullanımı ve MCP', 'Agents, tool use and MCP',
              ('Modelin araç çağırarak çok adımlı bir işi kendi yürütmesi. MCP, araçları modellere bağlamanın '
               'ortak standardı oldu.',
               'A model carrying out a multi-step job by calling tools. MCP has become the common standard for '
               'connecting tools to models.'),
              ('Araç tanımı, ajan döngüsü, bellek, çok ajanlı akış, MCP sunucusu yazmak, insan onayı',
               'Tool definitions, the agent loop, memory, multi-agent flows, writing an MCP server, human approval'),
              ['modelcontextprotocol.io', 'gofastmcp.com', 'registry.modelcontextprotocol.io', 'github.com/modelcontextprotocol/servers',
               'langchain.com/langgraph', 'openai.github.io/openai-agents-python', 'crewai.com', 'pydantic.dev/docs/ai/overview',
               'youtube.com/playlist?list=pl4cuxegkcc9g4yjebqchhfjwkq9triivy',
               ('makale', 'Anthropic: Building effective agents', 'https://www.anthropic.com/engineering/building-effective-agents')]),
            T('cati-y', 'Çatılar', 'Frameworks',
              ('LangChain, LlamaIndex ve benzerleri tekrar eden işleri hazır getirir; ama önce çatısız, doğrudan '
               'API ile bir şey kurmak, çatının ne sakladığını gösterir.',
               'LangChain, LlamaIndex and the like bring the repeated work ready-made; but building something on '
               'the bare API first shows what the framework hides.'),
              ('LangChain ve LangGraph, LlamaIndex, Haystack, Pydantic AI, DSPy',
               'LangChain and LangGraph, LlamaIndex, Haystack, Pydantic AI, DSPy'),
              ['docs.langchain.com/oss/python/langchain/overview', 'python.langchain.com/docs/tutorials/agents', 'llamaindex.ai',
               'docs.llamaindex.ai/en/stable/module_guides/workflow', 'haystack.deepset.ai', 'pydantic.dev/docs/ai/overview', 'dspy.ai',
               'microsoft.github.io/autogen'],
              kind='alt'),
        ]),
        S('Üretime hazır', 'Production ready', [
            T('deger', 'Değerlendirme ve gözlemlenebilirlik', 'Evaluation and observability',
              ('“İyi görünüyor” bir ölçü değil. Test kümesi, otomatik metrikler ve izleme olmadan bir istem '
               'değişikliğinin neyi bozduğu bilinmez.',
               '"Looks good" is not a measure. Without a test set, automatic metrics and tracing, nobody knows what '
               'a prompt change broke.'),
              ('Değerlendirme kümesi, model-yargıç, RAG metrikleri, izleme (tracing), maliyet ve gecikme takibi',
               'Eval sets, LLM-as-judge, RAG metrics, tracing, cost and latency tracking'),
              ['docs.ragas.io', 'promptfoo.dev', 'trulens.org', 'langfuse.com', 'arize.com/phoenix', 'smith.langchain.com',
               'helicone.ai', 'wandb.ai/site/weave',
               ('makale', 'Hamel Husain: Your AI product needs evals', 'https://hamel.dev/blog/posts/evals/')]),
            T('guvenlik-y', 'Güvenlik: istem enjeksiyonu ve korkuluklar', 'Safety: prompt injection and guardrails',
              ('Model, okuduğu metindeki talimatlara kanabilir. Girdi ve çıktıyı denetlemek, araç yetkilerini '
               'daraltmak ve kişisel veriyi ayıklamak şart.',
               'A model can be fooled by instructions inside the text it reads. Checking input and output, '
               'narrowing tool permissions and stripping personal data are a must.'),
              ('İstem enjeksiyonu, jailbreak, veri sızıntısı, korkuluk çatıları, kişisel veri ayıklama, OWASP LLM Top 10',
               'Prompt injection, jailbreaks, data leakage, guardrail frameworks, PII redaction, OWASP LLM Top 10'),
              ['github.com/fonduai/awesome-prompt-injection', 'guardrailsai.com/hub', 'github.com/nvidia/nemo-guardrails',
               'microsoft.github.io/presidio', 'lakera.ai', 'promptfoo.dev',
               ('resmi', 'OWASP Top 10 for LLM Applications', 'https://genai.owasp.org/llm-top-10/'),
               ('pratik', 'Gandalf (Lakera)', 'https://gandalf.lakera.ai/')]),
            T('sunum', 'Sunum ve ölçek', 'Serving and scale',
              ('Modeli kullanıcıya hızlı ve ucuz ulaştırmak: önbellek, toplu istek, uygun model seçimi ve kendi '
               'sunucunda çalıştırmak için vLLM.',
               'Getting the model to users fast and cheaply: caching, batching, picking the right model size and '
               'vLLM for running it on your own servers.'),
              ('İstem önbelleği, toplu işleme, gecikme ve maliyet dengesi, vLLM, GPU kiralama, yönlendirme',
               'Prompt caching, batching, the latency and cost trade-off, vLLM, renting GPUs, model routing'),
              ['docs.vllm.ai', 'replicate.com', 'together.ai', 'openrouter.ai', 'streamlit.io', 'github.com/lyogavin/airllm',
               ('resmi', 'Hugging Face: Text Generation Inference', 'https://huggingface.co/docs/text-generation-inference/index'),
               ('acik', 'LiteLLM', 'https://github.com/BerriAI/litellm')],
              kind='serbest'),
        ]),
    ],
}


ROADMAPS = [ON_YUZ, ARKA_UC, DEVOPS, GUVENLIK, SISTEM_AG, YZ]
