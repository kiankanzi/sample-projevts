# Five Persian websites

Five showcase sites for five kinds of business, designed and built from scratch: brand, logo, copy, pictures and code.
Each has a home page and two inner pages, reads right to left, and works on phones.

| Folder | Business | What to try first |
| --- | --- | --- |
| [`golpar`](golpar/index.html) | گلپر, restaurant, Tehran | Scroll the home page: one long table travels from the Caspian to the Gulf |
| [`sayesar`](sayesar/index.html) | سایه‌سار, courtyard hotel, Yazd | Scroll the home page: the sun crosses the courtyard, from dawn to stars |
| [`raj`](raj/index.html) | رَج, architecture studio, Isfahan | Drag across the brick wall, then design your own on the studio page |
| [`sepidar`](sepidar/index.html) | سپیدار, dental clinic, Shiraz | Click the tooth that hurts |
| [`tahvil`](tahvil/index.html) | تحویل, mechanical watches, Tehran | Scroll to the end of the watch and press «بروید به همان لحظه» |

## Opening them

Double-click any `index.html`. There is nothing to install or build.

To publish, upload a site's folder as it is to any static host. Each folder is self-contained and uses no outside
service, tracker or CDN.

On Vercel, make one project per site from this repository: set **Root Directory** to the site's folder, leave the framework
on **Other**, and name the project `golpar-ravand`, `sayesar-ravand`, `raj-ravand`, `sepidar-ravand` or `tahvil-ravand`.

Each page has a preview picture for when its link is shared. Telegram, WhatsApp and others need its full address, so
`og:image` points to `https://<site>-ravand.vercel.app/img/share.jpg`. If a site moves to another address, change it there.

## Good to know

- All five businesses are fictional. Addresses are invented and emails end in `.example`, so nothing can reach a real person.
- The forms check what is typed and show a confirmation, but they do not send anything. Connect them to a real service
  before using one for a client.
- Medical guesses, prices and opening hours are sample content.
- Every page ends with «طراحی و پیاده‌سازی توسط Ravand», linking to https://ravand.dev.

## Where the pictures come from

Every picture is original. The dishes, rooms, buildings, teeth and workshop scenes are modelled in code and rendered with
Blender. The brick wall and the watch are drawn live in the browser with three.js. No stock photos, no image generators.

## Changing things

Text, colours and layout can be edited directly in each site's HTML, CSS and `js/main.js`.

Two scripts are built from source because they include three.js:

```sh
cd source
npm install
npm run build      # writes raj/js/wall.js and tahvil/js/watch.js
```

To render a picture again (Python 3.13 with `pip install bpy==5.3.1 numpy`):

```sh
cd source/blender
RENDER_OUT=/tmp/renders python tahvil_stills.py haftsin
```

Name one picture, several, or none for all. `RENDER_Q=0.3 RENDER_SAMPLES=16` gives a quick preview. A full-size picture
takes roughly 2 to 20 minutes on four processor cores.

## Licences

Fonts are under the SIL Open Font License; the text is beside them in each `fonts/OFL.txt`. three.js is MIT licensed.

## What we learned from award winners

The plan and design decisions are in [`DESIGN.md`](DESIGN.md). Sites and articles studied:

- Watches: [Longines Spirit Flyback](https://www.awwwards.com/longines-spirit-flyback-by-immersive-garden.html),
  [Urban Jürgensen](https://www.awwwards.com/sites/urban-jurgensen),
  [Cartier at Watches & Wonders](https://www.awwwards.com/watches-wonders-immersive-experience-for-cartier.html),
  [The Watch](https://www.awwwards.com/sites/the-watch)
- Hotels: [Schlosshotel Kitzbühel](https://www.awwwards.com/sites/schlosshotel-kitzbuhel),
  [Grand Hotel Central](https://www.awwwards.com/sites/grand-hotel-central),
  [Hotel Jägerhof](https://www.awwwards.com/sites/hotel-jagerhof),
  [Profitroom on award-winning hotel sites](https://www.profitroom.com/articles/award-winning-hotel-website-design)
- Architecture: [Studio Foundry](https://www.awwwards.com/sites/studio-foundry),
  [Arkitektkontoret Vest](https://www.awwwards.com/sites/arkitektkontoret-vest)
- Restaurants: [Ballena](https://www.awwwards.com/sites/ballena-fine-dining)
- Dental: [Azuro Digital's roundup](https://azurodigital.com/dental-website-examples/),
  [Colorlib's roundup](https://colorlib.com/wp/dentist-websites/). No juried award covers dental sites, so these are
  editors' picks.
