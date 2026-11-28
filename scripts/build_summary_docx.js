// Builds the management summary as a Word document.
const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, LevelFormat, ExternalHyperlink, AlignmentType,
} = require('docx');

const FONT = 'Calibri';
const p = (text, opts = {}) => new Paragraph({ spacing: { after: 120 }, ...opts, children: [new TextRun({ text, font: FONT, size: 22 })] });
const rich = (runs, opts = {}) => new Paragraph({ spacing: { after: 120 }, ...opts, children: runs.map(r => new TextRun({ font: FONT, size: 22, ...r })) });
const h = text => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text })] });
const link = (text, url) => new ExternalHyperlink({ link: url, children: [new TextRun({ text, style: 'Hyperlink', font: FONT, size: 22 })] });

const rows = [
  ['Rent has outrun pay', 'Since 2019, a typical Keys 1-bedroom rent rose 53%; restaurant pay rose 40%; inflation 26%'],
  ['Rent takes over half of restaurant pay', 'A 1-bedroom costs 55% of average restaurant pay and 43% of hotel pay. Affordable is 30%'],
  ['The wage needed is nearly double', 'Renting a 1-bedroom alone takes about $36.60/hour full-time; average restaurant pay is about $19.80/hour'],
  ['There is almost no one left to hire', 'Hospitality jobs hit a record 18,336 in 2025 with unemployment at 2.8%'],
  ['Staffing has caught up with tourism', 'Real bed tax per hospitality job peaked in 2021 and is back to the 2016-2019 level'],
  ['September empties the workforce', 'Keys restaurant jobs fall 12-15% from spring to September every year'],
  ['The Keys move with Miami', 'Hotel job growth correlates 0.83 with Miami-Dade; unemployment 0.79; seasonal shape 0.97'],
  ['But the Keys swing much harder', 'Spring-to-September swing: Keys restaurants 13.2 points vs Miami 3.8'],
  ['Miami now pays hotel workers more', '2025 average hotel pay: Miami $1,091/week vs Keys $1,028. Equal in 2019. 1-bedroom rent about the same (~$1,900)'],
];
const W = [3000, 6360];
const border = { style: BorderStyle.SINGLE, size: 4, color: 'BFBFBF' };
const borders = { top: border, bottom: border, left: border, right: border };
const cell = (text, w, header) => new TableCell({
  width: { size: w, type: WidthType.DXA }, borders,
  shading: header ? { type: ShadingType.CLEAR, color: 'auto', fill: '1F4E79' } : undefined,
  margins: { top: 60, bottom: 60, left: 100, right: 100 },
  children: [new Paragraph({ children: [new TextRun({ text, font: FONT, size: 20, bold: header, color: header ? 'FFFFFF' : undefined })] })],
});
const table = new Table({
  width: { size: 9360, type: WidthType.DXA }, columnWidths: W,
  rows: [new TableRow({ tableHeader: true, children: [cell('Finding', W[0], true), cell('Evidence', W[1], true)] }),
         ...rows.map(([a, b]) => new TableRow({ children: [cell(a, W[0]), cell(b, W[1])] }))],
});

const recs = [
  ['Workforce housing. ', 'Housing is the biggest gap. Master-lease or buy staff units, partner with other employers, and use county workforce housing programs.'],
  ['Pay that tracks rent and Miami. ', 'Review wages each year against local rent and against Miami-Dade hotel and restaurant pay. Target housing stipends at hard-to-fill roles.'],
  ['Keep people through September. ', 'Guarantee minimum hours, cross-train between front desk, F&B and housekeeping, and schedule projects and training for the slow season.'],
  ['Make the commute worth it. ', 'Miami jobs pay about the same without the drive. Shuttles, carpools, gas stipends and paid drive time widen the hiring pool.'],
  ['Use seasonal visas with housing. ', 'H-2B and J-1 workers can cover the winter peak, but only if housing is lined up first.'],
  ['Track turnover. ', 'Measure 90-day retention, fall rehire rate and cost per hire so each fix can be judged on results.'],
];
const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', run: { font: FONT, size: 40, bold: true, color: '1F4E79' }, paragraph: { spacing: { before: 0, after: 80 }, keepNext: true } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 28, bold: true, color: '1F4E79' }, paragraph: { spacing: { before: 280, after: 100 }, keepNext: true, outlineLevel: 0 } },
    ],
  },
  numbering: { config: [{ reference: 'recs', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 360 } } } }] },
                        { reference: 'links', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 360 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1080, bottom: 1080, left: 1440, right: 1440 } } },
    children: [
      new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun({ text: 'Who Can Afford to Work in the Keys? Hospitality Staffing in Islamorada' })] }),
      rich([{ text: 'Prepared by Brandon Means · November 28, 2026', color: '595959' }], { spacing: { after: 200 } }),

      h('The short answer'),
      p('Islamorada employers are not short of staff because there is too much work per person. They are short because living near the job costs more than the job pays. Rent has grown faster than hospitality pay, almost everyone who wants a job already has one, and every September the Keys shed far more jobs than Miami does.'),
      p('Miami-Dade, the labor market next door, now pays hotel workers more for about the same rent, without the drive down US-1. This summary uses public data from 2014 to 2026 for Monroe County and Miami-Dade.'),

      h('What the data shows'),
      table,

      h('What it means for an Islamorada hotel'),
      p('Higher pay alone no longer sets the Keys apart. Miami caught up on hotel pay, and both counties are tight labor markets. The strongest reasons to choose an Islamorada job are housing, steady hours through the fall, and a commute that is paid for or shared.'),

      h('Recommendations'),
      ...recs.map(([b, t]) => rich([{ text: b, bold: true }, { text: t }], { numbering: { reference: 'recs', level: 0 }, spacing: { after: 80 } })),

      h('Data and method'),
      p("Jobs and wages come from the BLS Quarterly Census of Employment and Wages for Monroe and Miami-Dade counties. Rents are HUD Fair Market Rents. Unemployment and labor force come from BLS data via FRED. Tourism demand uses Monroe County bed tax collections. Data was cleaned and analyzed in Python (pandas, matplotlib)."),
      rich([{ text: 'Limitations: ', bold: true }, { text: 'Islamorada is not published separately, so figures are county-level. Wages are averages that include reported tips. Fair Market Rent is a typical rent, not an asking rent, and Miami-Dade\'s covers the whole metro area. Correlations show what moves together, not what causes what. The COVID period and Hurricane Irma (2017) were left out of the correlation and seasonal averages.' }]),
      rich([{ text: 'See the work:', bold: true }], { spacing: { after: 60 } }),
      new Paragraph({ numbering: { reference: 'links', level: 0 }, children: [link('Interactive dashboard (Tableau Public)', 'https://public.tableau.com/app/profile/brandon.means/viz/IslamoradaHospitalityStaffingWhoCanAffordtoWorkintheKeys/WhoCanAffordtoWorkintheKeysIslamoradaHospitalityStaffing')] }),
      new Paragraph({ numbering: { reference: 'links', level: 0 }, children: [link('Full project, data and code (GitHub)', 'https://github.com/brandonlmeans/islamorada-hospitality-staffing')] }),
    ],
  }],
});

Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[2], b); console.log('wrote', process.argv[2]); });
