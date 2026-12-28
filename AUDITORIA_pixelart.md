# Auditoría de Pixel Art — Mystic Emporium

**Criterio:** todo debe verse **frontal / top-down plano** (estilo Image #1, zona natural).
Se considera **anomalía** cualquier sprite con **perspectiva fronto-lateral / isométrica**
(caras laterales o superior con volumen 3D, estilo Image #2).
La variación de **tamaño** en objetos NO es anomalía (un árbol grande tiene más píxeles).

Montajes de revisión: `scratchpad/audit/ANOM_strong.png`, `ANOM_moderate.png`, `env_00..06.png`.

---

## 1) Anomalías de perspectiva

### 🔴 FUERTES — isométrico claro (base/caras 3D, tipo Image #2)
Prioridad máxima. Rompen el plano frontal de forma evidente.

- `art/sprites/environment/ws_forja.png`  ← forja sobre base isométrica (el caso más claro)
- `siege_turret.png` + `siege_turret_icon.png`
- `siege_frost_turret.png` + `siege_frost_turret_icon.png`
- `siege_mortar.png` + `siege_mortar_icon.png`
- `siege_tesla.png` + `siege_tesla_icon.png`
- `siege_trap.png` + `siege_trap_icon.png`
- `siege_fire_trap.png` + `siege_fire_trap_icon.png`
- `siege_trophy.png` + `siege_trophy_icon.png`
- `desk.png`

> Nota: TODO el set de **asedio** (torretas/trampas/mortero/tesla/trofeo) está sobre
> pedestales/plataformas isométricas. Es el bloque más coherente a rehacer de una vez.

### 🟠 MODERADAS — perspectiva 3/4 (cara superior en fuga: mesas, escritorios, sofás, estantes)
- `decoration_reception_desk.png`
- `decoration_sofa_rojo.png`
- `decoration_cozy_armchair.png`
- `decoration_display_case.png`
- `decoration_shelf.png`
- `decoration_wall_shelf_books.png`
- `decoration_kitchen_stove.png`
- `decoration_potion_rack.png`
- `decoration_workbench.png`
- `decoration_wood_table.png`
- `decoration_round_table.png`
- `decoration_mesa_cuadrada.png`
- `decoration_mesa_redonda_madera.png`
- `decoration_mesa_alquimia.png`
- `decoration_mesa_banquete.png`
- `decoration_mesa_te.png`
- `decoration_garden_bench.png`
- `decoration_taburete.png`

### 🟡 LEVES — perspectiva ligera (sillas, cofres, misc)
- `decoration_dining_chair.png`, `decoration_silla_cojin.png`, `rc_silla_espera.png`
- `decoration_dining_table.png`
- `decoration_bed_single.png`, `decoration_straw_bed.png`
- `decoration_cash_register.png`, `decoration_chalkboard.png`
- `decoration_estante_bajo.png`, `decoration_dresser.png`, `decoration_nightstand.png`
- `decoration_guest_book.png`, `decoration_treasure_chest.png`, `decoration_blanket_chest.png`
- `decoration_tarot_pile.png`, `decoration_tome_stack.png`
- `decoration_wheelbarrow.png`, `decoration_haybale.png`

### ⚪ PERFIL LATERAL — no isométrico, pero no-frontal (decidir si aplica la regla)
Critters de perfil y sillas direccionales. Común en RPGs top-down, pero rompe
"siempre de frente" si se aplica estricto.
- `bird_base.png`, `bird_fly.png`, `critter_bird.png`, `critter_fox.png`, `critter_squirrel.png`
- `customer_chair_left.png`, `customer_chair_right.png` (variantes direccionales)

### ✅ CORRECTOS (frontal/top-down) — referencia de estilo bueno
Árboles (`tree_oak/pine/cherry/willow/birch`, `wood_node`, `biome_pine_snow`),
nodos (`herb_node`, `iron_node`, `crystal_node`, `forja_fundida_node`…),
estaciones frontales (`forge`, `ws_caldero`, `cauldron`, `bookshelf`, `rs_biblioteca`),
y todos los tiles de suelo (`deco_terreno_*`, `deco_suelo_*`) que son planos.

---

## 2) Dimensiones y tiles

- **Objetos:** tamaño variable = OK por diseño (árbol > seta).
- **Tiles — inconsistencia real de grid entre zonas:**
  - `art/tiles/floor/` → **64×64** (32 archivos)
  - `art/tiles/wall/`  → **64×64** (31 archivos)
  - `art/tiles/minish/`→ **16×16** (54 archivos) + 2 outliers (`32×32`, `128×80`)
  - No hay tiles de **32×32 de archivo** (salvo 1 outlier). Tu "32×32" es el tamaño
    **en pantalla** de los tiles minish (16 fuente ×2 NEAREST).
- **Discrepancia en la spec (`Catalogo_Maestro.xlsx`):**
  - README + hojas Tiles_Suelo/Tiles_Pared dicen **64×64**.
  - Hoja `Guia_Estilo` dice **Tiles Minish 16×16**.
  - Ninguna dice 32×32 de archivo → conviene fijar UNA convención y actualizar el Excel.

**Outliers a revisar en `art/tiles/minish/`:** el archivo de `32×32` y el de `128×80`
(no encajan con el grid 16×16 del resto).

---

## 3) Recomendación de orden de trabajo
1. **Set de asedio + `ws_forja`** (🔴): rehacer sin pedestal isométrico → base plana frontal.
2. **Mesas/escritorios/sofás/estantes** (🟠): aplanar la cara superior a vista frontal/top-down.
3. **Fijar convención de tiles** (16 vs 64) y unificar el grid entre zonas + actualizar Excel.
4. **Leves y perfil lateral**: decidir caso por caso (algunos pueden quedarse).
