import fs from "node:fs";
import path from "node:path";
import { config, fileReference, readJson, repositoryRoot } from "./hub-content.mjs";
import { collectThemes, idPattern, imageReference, requireLocales, validateListing } from "./hub-themes.mjs";

// Store catalog: see store/README.md. Themes come from themes/{src,dist}; every other kind uses
// store/<kind>/src/<id>/listing.json + store/<kind>/dist/<id>/{package, cover.webp, *.webp, build.json}.
export const storeKinds = ["theme", "wallpaper", "sounds", "controls", "font", "handle", "motion"];
const extraKinds = {
  wallpaper: { packageName: "item.ecxwall", maxPackageBytes: 8 * 1024 * 1024 },
  sounds: { packageName: "item.ecxsounds", maxPackageBytes: 4 * 1024 * 1024 },
  controls: { packageName: "item.ecxcontrols", maxPackageBytes: 4 * 1024 * 1024 },
  font: { packageName: "item.ecxfont", maxPackageBytes: 4 * 1024 * 1024 },
  handle: { packageName: "item.ecxhandle", maxPackageBytes: 1024 * 1024 },
  motion: { packageName: "item.ecxmotion", maxPackageBytes: 1024 * 1024 }
};
const storeRoot = path.join(repositoryRoot, "store");
const maxSwatch = 4;
const hexPattern = /^#[0-9A-Fa-f]{6}$/;
// Store tags may be plain ("pixel") or key:value ("script:cyrillic", "style:mono").
const tagPattern = /^[a-z0-9]+(?:-[a-z0-9]+)*(?::[a-z0-9]+(?:-[a-z0-9]+)*)?$/;

export function collectStore() {
  const errors = [];
  const categories = [];
  const items = [];

  const themes = collectThemes();
  errors.push(...themes.errors);
  categories.push(...themes.categories);
  items.push(...themes.items);

  for (const [kind, spec] of Object.entries(extraKinds)) {
    const kindRoot = path.join(storeRoot, kind);
    // A kind is published only when it is marked ready (store/<kind>/publish.json), so content that
    // is still being generated or translated never breaks a release.
    if (!fs.existsSync(path.join(kindRoot, "publish.json"))) continue;
    const kindCategories = readCategories(kind, path.join(kindRoot, "categories.json"), errors);
    const categoryIds = new Set(kindCategories.map((category) => category.id));
    categories.push(...kindCategories);
    const sourceRoot = path.join(kindRoot, "src");
    const distRoot = path.join(kindRoot, "dist");
    const directories = fs.existsSync(sourceRoot)
      ? fs.readdirSync(sourceRoot, { withFileTypes: true }).filter((entry) => entry.isDirectory()).map((entry) => entry.name).sort()
      : [];
    for (const id of directories) {
      const location = `store/${kind}/src/${id}`;
      let listing;
      try {
        listing = readJson(path.join(sourceRoot, id, "listing.json"));
      } catch (error) {
        errors.push(`${location}: unreadable listing.json (${error.message})`);
        continue;
      }
      if (!idPattern.test(id) || id.length < 3 || id.length > 48) errors.push(`${location}: id must match [a-z0-9-]{3,48}`);
      validateListing({ ...listing, tags: [] }, categoryIds, location, errors);
      for (const tag of listing.tags ?? []) if (!tagPattern.test(tag)) errors.push(`${location}: invalid tag ${tag}`);
      requireLocales(listing.name, `${location} name`, 40, errors);
      if (!Number.isInteger(listing.version) || listing.version < 1) errors.push(`${location}: version must be a positive integer`);
      if (listing.requiresPro !== undefined && typeof listing.requiresPro !== "boolean") errors.push(`${location}: requiresPro must be true or false`);
      if (listing.minAppVersionCode !== undefined && !Number.isInteger(listing.minAppVersionCode)) errors.push(`${location}: minAppVersionCode must be an integer`);
      const swatch = listing.swatch ?? [];
      if (!Array.isArray(swatch) || swatch.length > maxSwatch || swatch.some((value) => !hexPattern.test(value))) errors.push(`${location}: swatch must be up to ${maxSwatch} #RRGGBB values`);

      const outDir = path.join(distRoot, id);
      const packagePath = path.join(outDir, spec.packageName);
      const coverPath = path.join(outDir, "cover.webp");
      if (!fs.existsSync(packagePath) || !fs.existsSync(coverPath)) {
        errors.push(`store/${kind}/dist/${id}: needs ${spec.packageName} and cover.webp`);
        continue;
      }
      const packageSize = fs.statSync(packagePath).size;
      if (packageSize > spec.maxPackageBytes) errors.push(`${location}: package exceeds ${spec.maxPackageBytes / 1024 / 1024} MB`);
      const gallery = fs.readdirSync(outDir)
        .filter((name) => name.endsWith(".webp") && name !== "cover.webp" && !name.startsWith("xbox-"))
        .sort()
        .map((name) => imageReference(path.join(outDir, name), `${location} ${name}`, errors));
      items.push({
        id,
        kind,
        version: listing.version,
        requiresPro: listing.requiresPro === true,
        minAppVersionCode: listing.minAppVersionCode ?? 0,
        featured: listing.featured === true,
        publishedAt: listing.publishedAt,
        categories: listing.categories ?? [],
        // Controller skins also ship a neutral package (label-free art) that Nintendo and Sega apps install and
        // label themselves, and an Xbox package with its own pictures, so an untagged skin fits every app.
        // A "platform:<family>" tag still limits an item.
        tags: listing.tags ?? [],
        name: listing.name,
        description: listing.description,
        swatch,
        cover: imageReference(coverPath, `${location} cover`, errors),
        gallery,
        packageFile: fileReference(packagePath),
        sizeBytes: packageSize,
        ...neutralPackage(kind, outDir),
        ...xboxPackage(kind, outDir, spec, location, errors)
      });
    }
  }

  applyGenres(items, errors);

  const seen = new Map();
  for (const item of items) {
    if (seen.has(item.id)) errors.push(`store: id ${item.id} is used by both ${seen.get(item.id)} and ${item.kind}`);
    else seen.set(item.id, item.kind);
  }
  items.sort((a, b) => (Number(b.featured) - Number(a.featured)) || b.publishedAt.localeCompare(a.publishedAt) || a.id.localeCompare(b.id));
  const used = new Set(items.flatMap((item) => item.categories.map((category) => `${item.kind}:${category}`)));
  return {
    errors,
    categories: categories.filter((category) => used.has(`${category.kind}:${category.id}`)),
    items
  };
}

// Game genres an item suits (store/genres.json): apps match them against the games in the library for
// their "For your games" row. Items with none get no field, so the catalog stays as it was for them.
function applyGenres(items, errors) {
  const filePath = path.join(storeRoot, "genres.json");
  if (!fs.existsSync(filePath)) return;
  const map = readJson(filePath);
  const allowed = new Set(map.allowed ?? []);
  const location = "store/genres.json";
  const check = (key, genres) => {
    if (!Array.isArray(genres) || genres.length === 0) errors.push(`${location}: ${key} needs a list of genres`);
    else for (const genre of genres) if (!allowed.has(genre)) errors.push(`${location}: ${key} has unknown genre ${genre}`);
  };
  const tags = map.tags ?? {};
  const categories = map.categories ?? {};
  const byItem = map.items ?? {};
  Object.entries(tags).forEach(([key, genres]) => check(key, genres));
  Object.entries(categories).forEach(([key, genres]) => check(key, genres));
  Object.entries(byItem).forEach(([key, genres]) => check(key, genres));
  const ids = new Set(items.map((item) => item.id));
  for (const id of Object.keys(byItem)) if (!ids.has(id)) errors.push(`${location}: no item ${id}`);
  const usedTags = new Set(items.flatMap((item) => item.tags ?? []));
  for (const tag of Object.keys(tags)) if (!usedTags.has(tag)) errors.push(`${location}: no item has tag ${tag}`);
  const usedCategories = new Set(items.flatMap((item) => (item.categories ?? []).map((category) => `${item.kind}:${category}`)));
  for (const key of Object.keys(categories)) if (!usedCategories.has(key)) errors.push(`${location}: no ${key} items`);
  for (const item of items) {
    const genres = new Set(byItem[item.id] ?? []);
    for (const tag of item.tags ?? []) for (const genre of tags[tag] ?? []) genres.add(genre);
    for (const category of item.categories ?? []) for (const genre of categories[`${item.kind}:${category}`] ?? []) genres.add(genre);
    if (genres.size > 0) item.genres = [...genres].sort();
  }
}

// Controller skins: the label-free variant that Nintendo and Sega apps install instead of item.ecxcontrols.
function neutralPackage(kind, outDir) {
  if (kind !== "controls") return {};
  const neutralPath = path.join(outDir, "neutral.ecxcontrols");
  if (!fs.existsSync(neutralPath)) return {};
  return { neutralPackageFile: fileReference(neutralPath), neutralSizeBytes: fs.statSync(neutralPath).size };
}

// Controller skins: the variant with the buttons of the Xbox pads, its cover and in-game picture (EmuCoreB).
function xboxPackage(kind, outDir, spec, location, errors) {
  if (kind !== "controls") return {};
  const packagePath = path.join(outDir, "xbox.ecxcontrols");
  if (!fs.existsSync(packagePath)) return {};
  const coverPath = path.join(outDir, "xbox-cover.webp");
  const ingamePath = path.join(outDir, "xbox-ingame.webp");
  if (!fs.existsSync(coverPath) || !fs.existsSync(ingamePath)) {
    errors.push(`${location}: xbox.ecxcontrols needs xbox-cover.webp and xbox-ingame.webp`);
    return {};
  }
  const size = fs.statSync(packagePath).size;
  if (size > spec.maxPackageBytes) errors.push(`${location}: Xbox package exceeds ${spec.maxPackageBytes / 1024 / 1024} MB`);
  return {
    xboxPackageFile: fileReference(packagePath),
    xboxSizeBytes: size,
    xboxCover: imageReference(coverPath, `${location} xbox-cover`, errors),
    xboxGallery: [imageReference(ingamePath, `${location} xbox-ingame`, errors)]
  };
}

function readCategories(kind, filePath, errors) {
  if (!fs.existsSync(filePath)) return [];
  const categories = readJson(filePath);
  const ids = new Set();
  for (const category of categories) {
    category.kind = kind;
    if (!idPattern.test(category.id ?? "")) errors.push(`store/${kind}/categories.json: invalid id ${category.id}`);
    if (ids.has(category.id)) errors.push(`store/${kind}/categories.json: duplicate ${category.id}`);
    ids.add(category.id);
    requireLocales(category.labels, `store/${kind}/categories.json ${category.id}.labels`, 32, errors);
  }
  return categories;
}

export function storeCatalog(store) {
  return { formatVersion: 1, releaseId: config.releaseId, categories: store.categories, items: store.items };
}
