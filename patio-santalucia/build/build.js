const pptxgen = require("pptxgenjs");
const path = require("path");

const OUT = process.argv[2];
const A = (f) => path.join("/home/user/job-presentations/patio-santalucia/assets", f);

// Colores tomados de las slides de referencia de PATIO Campus
const NAVY_BG = "1F114E";   // fondo portada
const NAVY = "0D1972";      // cabecera "Estratégicos"
const INK = "1F1A4E";       // texto títulos / cuerpo
const BLUE = "5FA0FF";      // azul claro
const GRAY = "5E5E5E";
const LGRAY = "E8E7EE";
const PANEL = "E6E8F1";     // panel lavanda
const SUB = "6E9BFF";       // subtítulo portada

const HEAD = "Calibri Light";
const BODY = "Calibri";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.title = "Informe PATIO Campus - SANTALUCÍA";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };

// ---------- Layouts ----------
pres.defineSlideMaster({
  title: "PORTADA",
  background: { color: NAVY_BG },
  objects: [
    { image: { path: A("logo_white.png"), x: 10.75, y: 0.42, w: 1.95, h: 0.666 } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENIDO",
  background: { color: "FFFFFF" },
  objects: [
    { text: { text: "2026", options: { x: 6.17, y: 0.12, w: 1, h: 0.25, fontFace: BODY, fontSize: 8, color: "A6A6A6", align: "center", margin: 0 } } },
    { image: { path: A("logo_navy.png"), x: 11.95, y: 0.3, w: 0.95, h: 0.325 } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 11.1, h: 1.2, fontFace: HEAD, fontSize: 36, color: INK, align: "left", valign: "middle", margin: 0 }, text: "" } },
  ],
});

const notes = (s, t) => s.addNotes(t);

// ---------- 1. Portada ----------
{
  const s = pres.addSlide({ masterName: "PORTADA" });
  s.addImage({ path: A("cover_photo_round.png"), x: 0.62, y: 1.46, w: 12.13, h: 5.75, altText: "Asistentes a un evento de PATIO Campus" });
  // panel oscuro en forma de L sobre la foto
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.2, y: 1.1, w: 7.22, h: 4.38, fill: { color: NAVY_BG }, line: { color: NAVY_BG }, rectRadius: 0.12, objectName: "Panel portada" });
  s.addText("Informe PATIO Campus", { x: 0.62, y: 2.45, w: 6.7, h: 2.1, fontFace: HEAD, fontSize: 60, color: "FFFFFF", valign: "bottom", margin: 0, isTextBox: true, lineSpacingMultiple: 0.95 });
  s.addText("SANTALUCÍA", { x: 0.62, y: 4.7, w: 6.7, h: 0.55, fontFace: HEAD, fontSize: 28, color: SUB, valign: "top", margin: 0, isTextBox: true });
}

// ---------- 2. Tipo de membresía ----------
{
  const s = pres.addSlide({ masterName: "CONTENIDO" });
  s.addImage({ path: A("team_photo.png"), x: 0.6, y: 0.45, w: 1.75, h: 2.37, altText: "Miembros de la comunidad PATIO Campus" });
  s.addText("Tipo de membresía de PATIO Campus", { x: 2.75, y: 0.75, w: 9.0, h: 1.0, fontFace: HEAD, fontSize: 44, color: INK, margin: 0, valign: "middle", isTextBox: true });

  const colX = 7.6, colW = 3.9;
  s.addShape(pres.shapes.RECTANGLE, { x: colX, y: 2.05, w: colW, h: 0.95, fill: { color: NAVY }, line: { color: NAVY }, objectName: "Cabecera Estratégicos" });
  s.addText([
    { text: "Estratégicos", options: { fontSize: 22, breakLine: true } },
    { text: "Líderes de la innovación", options: { fontSize: 10, bold: true, breakLine: true } },
    { text: "45.000 €", options: { fontSize: 20, bold: true } },
    { text: " + IVA", options: { fontSize: 9, bold: true } },
  ], { x: colX, y: 2.05, w: colW, h: 0.95, fontFace: BODY, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });

  const rows = [
    ["Invitación a mesas redondas y eventos corporativos", ""],
    ["Acceso a eventos mensuales con startups y pitches", ""],
    ["Integración en la comunidad PATIO Campus y acceso a perks", ""],
    ["Uso de Ágora y salas Labs", "Ágora: 4 usos/año\nSalas Labs: 8 usos/año"],
    ["Uso de puestos flexibles", "1 puesto flex"],
    ["Difusión de iniciativas en la comunidad PATIO Campus", "Convocatoria a\nComunidad PATIO"],
    ["Participación en grupos de trabajo multi-corporate (squads)", "Squad pilotos y\ntemáticos"],
    ["Formaciones y talleres aplicados a negocio e innovación", ""],
  ];
  const y0 = 3.05, rh = 0.53;
  rows.forEach(([label, detail], i) => {
    const y = y0 + i * rh;
    s.addText(label, { x: 1.2, y, w: 6.1, h: rh, fontFace: BODY, fontSize: 13, color: INK, align: "right", valign: "middle", margin: 0, isTextBox: true });
    s.addImage({ path: A("check.png"), x: colX + 0.2, y: y + (rh - 0.27) / 2, w: 0.27, h: 0.27, altText: "Incluido" });
    if (detail) s.addText(detail, { x: colX + 0.6, y, w: colW - 0.6, h: rh, fontFace: BODY, fontSize: 11.5, color: INK, valign: "middle", margin: 0, isTextBox: true });
    if (i < rows.length - 1 || true) s.addShape(pres.shapes.LINE, { x: 0.9, y: y + rh, w: 10.9, h: 0, line: { color: "333333", width: 0.75, dashType: "sysDot" }, objectName: "Separador " + (i + 1) });
  });
}

// ---------- 3. Miembro Estratégico (réplica) ----------
{
  const s = pres.addSlide({ masterName: "CONTENIDO" });
  s.addText([
    { text: "Miembro " },
    { text: "Estratégico", options: { bold: true, fontFace: BODY } },
    { text: " de PATIO Campus" },
  ], { placeholder: "title" });
  // barra de colores como en el original
  const by = 1.58, bh = 0.11;
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: by, w: 10.4, h: bh, fill: { color: NAVY }, line: { color: NAVY }, objectName: "Barra Estratégicos" });
  s.addShape(pres.shapes.RECTANGLE, { x: 10.4, y: by, w: 1.0, h: bh, fill: { color: BLUE }, line: { color: BLUE }, objectName: "Barra Ejecutivos" });
  s.addShape(pres.shapes.RECTANGLE, { x: 11.4, y: by, w: 0.98, h: bh, fill: { color: GRAY }, line: { color: GRAY }, objectName: "Barra Colaboradores" });
  s.addShape(pres.shapes.RECTANGLE, { x: 12.38, y: by, w: 0.953, h: bh, fill: { color: LGRAY }, line: { color: LGRAY }, objectName: "Barra Residentes" });
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 1.82, w: 13.333, h: 5.68, fill: { color: PANEL }, line: { color: PANEL }, objectName: "Panel" });

  const pill = (label, x, y, border) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 1.42, h: 0.4, rectRadius: 0.2, fill: { color: "FFFFFF" }, line: { color: border, width: 1.25 }, objectName: "Etiqueta " + label });
    s.addText(label, { x, y, w: 1.42, h: 0.4, fontFace: BODY, fontSize: 15, color: INK, align: "center", valign: "middle", margin: 0, isTextBox: true });
  };
  const bullets = (items, x, y, w, h) => {
    const runs = [];
    items.forEach((it, i) => {
      const parts = Array.isArray(it) ? it : [it];
      parts.forEach((p, j) => {
        const isObj = typeof p === "object";
        const o = { fontSize: 13, color: INK, italic: isObj && p.i };
        
        if (j === parts.length - 1 && i < items.length - 1) o.breakLine = true;
        runs.push({ text: isObj ? p.t : p, options: o });
      });
    });
    s.addText(runs, { x, y, w, h, fontFace: BODY, valign: "top", margin: 0, isTextBox: true, objectName: "BUL-2-" + Math.round(y*100) });
  };

  const LX = 0.47, LT = 1.95, RX = 6.1, RT = 7.58;
  pill("Conecta", LX, 2.08, BLUE);
  bullets([
    "Invitación a mesas redondas mensuales y actividades con corporaciones, startups y partners estratégicos",
    "Encuentros exclusivos para directivos con líderes de innovación",
  ], LT, 2.12, 4.05, 1.2);
  pill("Descubre", LX, 3.8, INK);
  bullets([[ "Acceso a eventos mensuales “", { t: "Converge", i: true }, "”, con pitches de startups y networking" ]], LT, 3.84, 4.05, 0.7);
  pill("Colabora", LX, 4.78, INK);
  bullets([[ "Participación en grupos de trabajo multi-corporate para transformar retos de negocio en pilotos (", { t: "squads pilotos", i: true }, ") y compartir mejores prácticas y reflexiones (", { t: "squads temáticos", i: true }, ")" ]], LT, 4.82, 4.05, 1.2);
  pill("Aprende", LX, 6.07, INK);
  bullets(["Formaciones y talleres en IA aplicada a negocio, emprendimiento e innovación"], LT, 6.11, 4.05, 0.7);

  pill("Experimenta", RX, 2.08, BLUE);
  bullets([
    "4 usos del Ágora al año",
    "8 usos de las salas Labs al año",
    "1 puesto flexible",
    "2 reservas/mes de las salas de reuniones",
    "Acceso a reservas adicionales del espacio",
    "Acceso a perks comunidad PATIO",
  ], RT, 2.12, 4.6, 1.5);
  pill("Posiciona", RX, 3.8, BLUE);
  bullets([
    "Integración y visibilidad en la comunidad PATIO Campus",
    "Presencia en la narrativa y canales de comunicación del hub",
    "Difusión de iniciativas y eventos propios dentro de la comunidad cualificada de PATIO Campus",
    "Oportunidad de sponsorización de eventos PATIO",
    "Participación preferente en eventos PATIO Campus",
  ], RT, 3.84, 4.6, 1.9);

  s.addText("45.000 € + IVA", { x: 9.6, y: 6.65, w: 3.2, h: 0.5, fontFace: BODY, fontSize: 21, color: INK, align: "right", valign: "middle", margin: 0, isTextBox: true });
}

// ---------- utilidades de tabla ----------
const headCell = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 13 } });
const dot = { type: "dash", pt: 0.75, color: "9A9AB0" };
const none = { type: "none" };
const table = (s, header, rows, opts) => {
  const data = [header.map(headCell)];
  rows.forEach((r, i) => {
    data.push(r.map((c, j) => ({
      text: c,
      options: {
        bold: j === 0, color: INK, fontSize: opts.fontSize || 12.5,
        fill: { color: i % 2 === 0 ? "FFFFFF" : "F3F4F9" },
        border: [none, none, i === rows.length - 1 ? { type: "solid", pt: 1, color: NAVY } : dot, none],
      },
    })));
  });
  data[0].forEach((c) => (c.options.border = [none, none, none, none]));
  s.addTable(data, { x: opts.x, y: opts.y, w: opts.w, colW: opts.colW, rowH: opts.rowH, fontFace: BODY, valign: "middle", margin: [0.03, 0.12, 0.03, 0.12], autoPage: false });
};
const note = (s, runs, x, y, w, h) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: PANEL }, line: { color: PANEL }, objectName: "Nota" });
  s.addText(runs, { x: x + 0.25, y, w: w - 0.5, h, fontFace: BODY, fontSize: 13, color: INK, valign: "middle", margin: 0, isTextBox: true });
};

// ---------- 4. Actividades ----------
{
  const s = pres.addSlide({ masterName: "CONTENIDO" });
  s.addText("¿A cuántas actividades tendríamos acceso?", { placeholder: "title" });
  table(s, ["Actividad", "Frecuencia o acceso", "Qué supone"], [
    ["Squads", "3 grupos mensuales", "Hasta 33 sesiones anuales, considerando 11 meses de actividad."],
    ["Converge", "Presentaciones mensuales", "Aproximadamente 12 convocatorias anuales si se mantiene la frecuencia."],
    ["Connect", "Mesas redondas temáticas", "Acceso a la programación, sin número anual garantizado."],
    ["Summits", "Formato trimestral presentado por PATIO", "Hasta 4 convocatorias previstas si se mantiene el formato."],
    ["AI Academy", "Formación y talleres", "Incluidos, sin número anual de sesiones garantizado."],
    ["Demo days / building days", "Según programación", "Acceso sujeto a condiciones y plazas."],
    ["Encuentros directivos", "Incluidos", "Frecuencia pendiente de confirmar."],
    ["Eventos propios en Ágora", "4 usos anuales", "Para actividades organizadas por SANTALUCÍA."],
    ["Labs", "8 usos anuales", "Reuniones, talleres y encuentros propios."],
    ["Salas de reuniones", "2 reservas mensuales", "Hasta 24 reservas al año si se mantienen las condiciones."],
    ["Puesto flexible", "1", "Uso puntual del espacio de trabajo."],
  ], { x: 0.6, y: 1.6, w: 12.13, colW: [2.75, 3.45, 5.93], rowH: 0.38, fontSize: 12.5 });
  note(s, [
    { text: "Importante: ", options: { bold: true } },
    { text: "Las 33 sesiones de squads son una estimación de capacidad, no un calendario confirmado." },
  ], 0.6, 6.4, 12.13, 0.6);
}

// ---------- 5. Squads ----------
{
  const s = pres.addSlide({ masterName: "CONTENIDO" });
  s.addText("Los tres squads: ¿qué verticales tendríamos que cubrir?", { placeholder: "title" });
  table(s, ["Squad", "Vertical de SANTALUCÍA", "Perfil recomendado", "Dedicación"], [
    ["Innovación", "Innovación Corporativa", "Responsable con visión transversal y capacidad de activar retos.", "1 mañana/mes"],
    ["Transformación y Cultura", "Personas / Transformación / Adopción de IA", "Responsable de transformación organizativa o gestión del cambio.", "1 mañana/mes"],
    ["Nuevas Generaciones", "Marketing / Marca / Experiencia de Cliente", "Responsable que trabaje con nuevos públicos y clientes jóvenes.", "1 mañana/mes"],
  ], { x: 0.6, y: 1.6, w: 12.13, colW: [2.6, 3.4, 4.43, 1.7], rowH: [0.45, 0.62, 0.62, 0.62], fontSize: 13 });
  note(s, "PATIO prefiere una persona titular estable por squad, aunque admite sustituciones puntuales y acompañantes especializados.", 0.6, 4.6, 12.13, 0.6);

  // Dedicación mínima estimada
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 5.45, w: 2.6, h: 0.4, rectRadius: 0.2, fill: { color: "FFFFFF" }, line: { color: BLUE, width: 1.25 }, objectName: "Etiqueta dedicación" });
  s.addText("Dedicación mínima estimada", { x: 0.6, y: 5.45, w: 2.6, h: 0.4, fontFace: BODY, fontSize: 13, color: INK, align: "center", valign: "middle", margin: 0, isTextBox: true });
  s.addText("Para cubrir los tres squads:", { x: 3.5, y: 5.45, w: 9.2, h: 0.4, fontFace: BODY, fontSize: 14, color: INK, valign: "middle", margin: 0, isTextBox: true });
  s.addText([
    { text: "3 personas titulares", options: { bold: true } },
    { text: ", potencialmente de tres áreas diferentes.", options: { breakLine: true } },
    { text: "3 mañanas de trabajo al mes", options: { bold: true } },
    { text: ", una por persona.", options: { breakLine: true } },
    { text: "Hasta 33 asistencias individuales al año", options: { bold: true } },
    { text: "." },
  ], { x: 3.5, y: 5.9, w: 9.2, h: 1.1, fontFace: BODY, fontSize: 14, color: INK, valign: "top", margin: 0, isTextBox: true, objectName: "BUL-4-ded" });
}

// ---------- 6. Otras verticales ----------
{
  const s = pres.addSlide({ masterName: "CONTENIDO" });
  s.addText("¿Qué otras verticales necesitaríamos involucrar?", { placeholder: "title" });
  table(s, ["Vertical", "Actividades de interés"], [
    ["Inteligencia Artificial", "AI Academy, agentes de IA, automatización y productividad."],
    ["Tecnología y Ciberseguridad", "Soluciones tecnológicas, deeptech y seguridad."],
    ["Marketing", "GEO, posicionamiento digital y nuevas generaciones."],
    ["Personas / Transformación", "Cultura, adopción de IA y cambio organizativo."],
    ["Innovación Corporativa", "Innovación abierta, metodologías, scouting y pilotos."],
    ["Negocio / Atención al Cliente", "Aplicaciones de IA de voz y soluciones para retos comerciales y operativos."],
  ], { x: 0.6, y: 1.6, w: 12.13, colW: [3.8, 8.33], rowH: 0.55, fontSize: 14 });
  note(s, "El análisis de la programación de PATIO muestra que los squads no son las únicas actividades que requieren perfiles especializados.", 0.6, 6.0, 12.13, 0.65);
}

// ---------- 7. Valoración ----------
{
  const s = pres.addSlide({ masterName: "CONTENIDO" });
  s.addText("Valoración", { placeholder: "title" });

  // Columna izquierda
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.6, w: 5.9, h: 5.4, rectRadius: 0.1, fill: { color: PANEL }, line: { color: PANEL }, objectName: "Panel valoración" });
  s.addText([
    { text: "Por 45.000 € + IVA, no estaríamos contratando simplemente acceso a eventos. Estaríamos adquiriendo una oferta amplia que requiere:", options: { breakLine: true, paraSpaceAfter: 10 } },
    { text: "Participación estable en tres squads.", options: { bullet: { indent: 14 }, breakLine: true, paraSpaceAfter: 6 } },
    { text: "Implicación de IA, Tecnología, Marketing y Personas.", options: { bullet: { indent: 14 }, breakLine: true, paraSpaceAfter: 6 } },
    { text: "Coordinación de actividades y seguimiento.", options: { bullet: { indent: 14 }, breakLine: true, paraSpaceAfter: 6 } },
    { text: "Identificación de retos reales.", options: { bullet: { indent: 14 }, breakLine: true, paraSpaceAfter: 6 } },
    { text: "Capacidad de activar oportunidades y posibles pilotos.", options: { bullet: { indent: 14 } } },
  ], { x: 0.95, y: 1.6, w: 5.2, h: 5.4, fontFace: BODY, fontSize: 17, color: INK, valign: "middle", margin: 0, isTextBox: true });

  // Conclusión
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 6.85, y: 1.6, w: 5.88, h: 3.45, rectRadius: 0.1, fill: { color: NAVY }, line: { color: NAVY }, objectName: "Panel conclusión" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.15, y: 1.85, w: 1.6, h: 0.4, rectRadius: 0.2, fill: { color: "FFFFFF" }, line: { color: BLUE, width: 1.25 }, objectName: "Etiqueta conclusión" });
  s.addText("Conclusión", { x: 7.15, y: 1.85, w: 1.6, h: 0.4, fontFace: BODY, fontSize: 14, color: INK, align: "center", valign: "middle", margin: 0, isTextBox: true });
  s.addText([
    { text: "PATIO puede aportar valor a SANTALUCÍA, pero aprovechar la membresía Estratégica exigiría movilizar de forma recurrente a Innovación, Personas, Marketing y otras áreas especializadas.", options: { bullet: { indent: 14 }, breakLine: true, paraSpaceAfter: 10 } },
    { text: "Sin ese compromiso, Innovación asumiría principalmente un papel de coordinación y difusión, insuficiente para justificar los 45.000 € anuales más IVA.", options: { bullet: { indent: 14 } } },
  ], { x: 7.15, y: 2.45, w: 5.3, h: 2.45, fontFace: BODY, fontSize: 15, bold: true, color: "FFFFFF", valign: "top", margin: 0, isTextBox: true });

  // Recomendación
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 6.85, y: 5.3, w: 5.88, h: 1.7, rectRadius: 0.1, fill: { color: "FFFFFF" }, line: { color: BLUE, width: 1.5 }, objectName: "Panel recomendación" });
  s.addText([
    { text: "Recomendación: ", options: { bold: true } },
    { text: "No valoraría la membresía por el número total de actividades disponibles, sino por cuántas podríamos aprovechar realmente y qué resultados concretos esperamos obtener." },
  ], { x: 7.15, y: 5.3, w: 5.3, h: 1.7, fontFace: BODY, fontSize: 14.5, color: INK, valign: "middle", margin: 0, isTextBox: true });
}

pres.writeFile({ fileName: OUT }).then(() => console.log("written", OUT));
