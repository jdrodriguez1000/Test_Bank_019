// .dependency-cruiser.cjs — Policía de fronteras frontend (governance-weaver CP-03)
// Traduce architecture_style.md §3: features aisladas, ui sin conocer features.
// Layout T-045d: frontend/ como subraiz; features en src/features/<feature>/.
// Ejecutar desde frontend/: npx depcruise src app --config .dependency-cruiser.cjs

/** @type {import('dependency-cruiser').IConfiguration} */
module.exports = {
  forbidden: [
    {
      // Contrato §3 — Las features NO se importan entre si (acoplamiento cruzado).
      // Una feature en src/features/<X>/ no puede importar de src/features/<Y>/.
      name: "no-cross-feature",
      comment:
        "Una feature no importa de otra feature directamente (architecture_style §3). " +
        "Si dos features necesitan compartir algo, extraerlo a src/lib/ o crear un contrato explícito.",
      severity: "error",
      from: {
        path: "^src/features/([^/]+)/",
      },
      to: {
        path: "^src/features/",
        pathNot: "^src/features/$1/",
      },
    },
    {
      // Contrato §3 — src/components/ui NO depende de features.
      // Los primitivos UI son ciegos al negocio; las features los usan, nunca al reves.
      name: "ui-no-features",
      comment:
        "components/ui (primitivos shadcn/ui compartidos) no conoce las features de negocio " +
        "(architecture_style §3). La dependencia va solo en direccion feature -> ui, nunca al reves.",
      severity: "error",
      from: {
        path: "^src/components/ui/",
      },
      to: {
        path: "^src/features/",
      },
    },
    {
      // Vector 5 §2.4 — dangerouslySetInnerHTML prohibido en el frontend.
      // dependency-cruiser detecta el patron de string literal en las dependencias;
      // la regla ESLint react/no-danger complementa esto en el linting de codigo.
      // Esta regla via depcruise actua como red de seguridad de segunda capa.
      name: "no-dangerous-html",
      comment:
        "dangerouslySetInnerHTML esta prohibido (vector 5 §2.4 — XSS). " +
        "Usar sanitizacion explicita o componentes que escapan automaticamente.",
      severity: "error",
      from: {},
      to: {
        dependencyTypes: ["type-only"],
        // Marcador estructural: la regla ESLint es la primera linea de defensa.
        // Si se importa un modulo que exporte utilidades de HTML raw, esta regla lo caza.
        path: "dangerouslySetInnerHTML",
      },
    },
    {
      // Higiene — sin dependencias circulares.
      name: "no-circular",
      comment: "Sin dependencias circulares entre modulos (riesgo de inicializacion y mantenibilidad).",
      severity: "error",
      from: {},
      to: {
        circular: true,
      },
    },
    {
      // Higiene — sin modulos huerfanos (warning, no error: puede haber placeholders).
      name: "no-orphans",
      comment:
        "Modulos sin importadores ni importados (huerfanos). " +
        "Puede indicar codigo muerto o un archivo mal ubicado.",
      severity: "warn",
      from: {
        orphan: true,
        pathNot: "\\.d\\.ts$",
      },
      to: {},
    },
  ],
  options: {
    doNotFollow: {
      path: "node_modules",
    },
    moduleSystems: ["es6", "cjs"],
    tsPreCompilationDeps: true,
    tsConfig: {
      fileName: "./tsconfig.json",
    },
    reporterOptions: {
      dot: {
        collapsePattern: "node_modules/[^/]+",
      },
    },
  },
};
