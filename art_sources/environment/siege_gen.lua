-- Mystic Emporium :: generador procedural de props (vista FRONTAL / top-down plano)
-- Regla critica (Guia_Estilo): nada de isometrico. Silueta simetrica, sin caras en fuga.
-- Contorno #2b1b35. Salida: .aseprite editable + .png para el juego.
--
-- Sistema de coordenadas: se dibuja SIEMPRE en un "frame" cuya fila 57 es la base
-- del objeto (donde apoya en el suelo). El frame puede desbordar por arriba
-- (filas negativas hasta BUFTOP) para props altos; al volcar al lienzo final se
-- aplica el offset vertical necesario. Asi el pedestal compartido vale para 64x64,
-- 64x80, etc. sin retocar tablas.

local OUTDIR = "/tmp/claude-1000/-home-vaknadesu/d2d9f5c4-561f-4cd0-9f4f-c484d8229340/scratchpad/audit/"
local ARTDIR = "/home/vaknadesu/Proyectos/MysticEmporium/art_sources/environment/"

local BUFTOP = -28
local W, H, CX = 64, 64, 32   -- mutables por render

----------------------------------------------------------------------
-- buffer
----------------------------------------------------------------------
local function newbuf()
  local b = {}
  for y = BUFTOP, H - 1 do b[y] = {} end
  return b
end

local function put(b, x, y, c)
  x = math.floor(x + 0.5); y = math.floor(y + 0.5)
  if x >= 0 and x < W and y >= BUFTOP and y < H then b[y][x] = c end
end

local function get(b, x, y)
  if x >= 0 and x < W and y >= BUFTOP and y < H then return b[y][x] end
  return nil
end

local function hash(x, y)
  local v = math.sin(x * 12.9898 + y * 78.233) * 43758.5453
  return v - math.floor(v)
end

local BAYER = { [0] = { [0] = 0, [1] = 2 }, [1] = { [0] = 3, [1] = 1 } }

local function clampi(v, lo, hi)
  if v < lo then return lo elseif v > hi then return hi end
  return v
end

----------------------------------------------------------------------
-- paletas
----------------------------------------------------------------------
local OUT = { 43, 27, 53, 255 }

local STONE = {
  { 200, 194, 176, 255 }, { 168, 162, 144, 255 }, { 138, 133, 120, 255 },
  { 107, 103, 89, 255 },  { 79, 76, 66, 255 },
}

local GOLD   = { w = {255,233,168,255}, {240,192,96,255},  {210,125,44,255},  {133,90,20,255} }
local SILVER = { w = {238,246,252,255}, {196,209,224,255}, {146,161,182,255}, {96,110,132,255} }
local COPPER = { w = {255,214,160,255}, {226,150,84,255},  {176,100,48,255},  {112,58,26,255} }
-- bronce de fundicion: apagado y oscuro para que lea METAL, no duela de madera
local BRONZE = { w = {206,176,128,255}, {158,124,72,255},  {110,80,42,255},   {66,45,24,255} }
local STEEL  = { w = {226,232,240,255}, {176,186,200,255}, {126,136,152,255}, {84,92,108,255}, {52,58,70,255} }

local ICE   = { w = {240,253,255,255}, {193,238,252,255}, {126,201,240,255}, {70,146,204,255}, {40,90,146,255} }
local ARC   = { w = {240,220,255,255}, {196,150,255,255}, {150,95,225,255} }
local SPARK = { w = {232,255,255,255}, {158,238,252,255}, {84,192,236,255} }
local FIRE  = { w = {255,246,200,255}, {255,198,86,255},  {242,134,44,255},  {186,62,28,255}, {104,30,18,255} }
local BRICK = { w = {198,120,92,255},  {166,88,64,255},   {128,62,46,255},   {92,44,34,255},  {58,30,24,255} }
local WOOD  = { w = {196,146,96,255},  {162,112,68,255},  {124,80,48,255},   {86,54,32,255},  {56,34,22,255} }

----------------------------------------------------------------------
-- piedra con moteado + bisel + dithering
----------------------------------------------------------------------
local function stoneAt(b, x, y, cx, hw, vt)
  local span = 2 * hw + 1
  local t = (x - (cx - hw)) / span
  local idx = vt
  if t < 0.13 then idx = idx - 1 end
  if t > 0.87 then idx = idx + 1 end
  local n = hash(x, y)
  local bd = BAYER[(y % 2 + 2) % 2][x % 2] / 3.0
  if n > 0.86 then idx = idx - 1
  elseif n < 0.13 then idx = idx + 1
  elseif n + bd * 0.22 > 1.02 then idx = idx - 1 end
  put(b, x, y, STONE[clampi(idx, 1, 5)])
end

local URN    = { [36]=7,[37]=8,[38]=9,[39]=10,[40]=10,[41]=9,[42]=9,[43]=9,[44]=10,[45]=11,[46]=12,[47]=13,[48]=14,[49]=15 }
local PLINTH = { [50]=16,[51]=17,[52]=17,[53]=17,[54]=17,[55]=16,[56]=14,[57]=11 }

local function drawPedestal(b, rune)
  for y = 36, 49 do
    local hw = URN[y]
    local vt = 3
    if y <= 37 then vt = 2 end
    if y >= 41 and y <= 43 then vt = 4 end
    if y >= 47 then vt = 3 end
    for x = CX - hw, CX + hw do stoneAt(b, x, y, CX, hw, vt) end
  end
  for y = 50, 57 do
    local hw = PLINTH[y]
    local vt = 3
    if y == 50 then vt = 2 end
    if y == 54 or y >= 56 then vt = 4 end
    for x = CX - hw, CX + hw do stoneAt(b, x, y, CX, hw, vt) end
  end
  for _, p in ipairs({ {26,39},{26,40},{27,41},{27,42},{38,45},{38,46},{39,47},{24,52},{25,53},{41,51},{42,52} }) do
    if get(b, p[1], p[2]) then put(b, p[1], p[2], STONE[5]) end
  end
  local glyph = { "..#..", ".###.", "#.#.#", "..#..", "..#.." }
  for r = 1, #glyph do
    for c = 1, 5 do
      if glyph[r]:sub(c, c) == "#" then put(b, CX - 3 + c, 40 + r, rune) end
    end
  end
end

local COLLAR = { [30]=8,[31]=9,[32]=10,[33]=10,[34]=9,[35]=8 }

local function drawCollar(b, pal, gem)
  for y = 30, 35 do
    local hw = COLLAR[y]
    for x = CX - hw, CX + hw do
      local t = (x - (CX - hw)) / (2 * hw + 1)
      local c
      if y == 30 or y == 34 then c = pal.w
      elseif t < 0.14 then c = pal.w
      elseif t < 0.45 then c = pal[1]
      elseif t < 0.78 then c = pal[2]
      else c = pal[3] end
      if y == 35 then c = pal[3] end
      put(b, x, y, c)
    end
  end
  for _, gxo in ipairs({ -7, 0, 7 }) do
    put(b, CX + gxo, 32, gem[1]); put(b, CX + gxo, 33, gem[2])
    put(b, CX + gxo - 1, 32, pal[3]); put(b, CX + gxo + 1, 32, pal[3])
  end
end

----------------------------------------------------------------------
-- primitivas reutilizables
----------------------------------------------------------------------

-- cristal facetado
local function shard(b, cx, y0, y1, maxhw, pal)
  local span = y1 - y0
  for y = y0, y1 do
    local t = (y - y0) / span
    local hw = math.floor(maxhw * (t ^ 0.55) + 0.5)
    if hw < 0 then hw = 0 end
    for x = cx - hw, cx + hw do
      local u = (x - (cx - hw)) / (2 * hw + 1)
      local c
      if u < 0.15 then c = pal.w
      elseif u < 0.40 then c = pal[1]
      elseif u < 0.70 then c = pal[2]
      else c = pal[3] end
      if math.abs((x - cx) - (y - y0) * 0.28 + 1) < 0.55 then c = pal[1] end
      if y > y1 - 2 then c = pal[4] elseif y > y1 - 4 then c = pal[3] end
      put(b, x, y, c)
    end
    if hw >= 2 and t > 0.25 and t < 0.55 and (y % 4 == 1) then put(b, cx - hw + 1, y, pal.w) end
  end
end

-- lengua de fuego (nucleo claro, borde rojo)
local function flame(b, cx, ybase, hgt, pal, lean)
  for i = 0, hgt - 1 do
    local t = i / math.max(hgt - 1, 1)
    local wdt = math.floor((1 - t) ^ 0.62 * (hgt * 0.40) + 0.5)
    local xo = math.floor(lean * t * 3.0 + 0.5)
    for x = cx - wdt + xo, cx + wdt + xo do
      local u = math.abs(x - (cx + xo)) / math.max(wdt, 1)
      local c
      if t > 0.80 then c = pal[3]
      elseif u > 0.70 then c = pal[4]
      elseif u > 0.40 then c = pal[3]
      elseif t > 0.50 then c = pal[2]
      else c = pal.w end
      put(b, x, ybase - i, c)
    end
  end
end

-- anillo de piedra visto en cenital (para trampas de suelo)
local function stoneRing(b, cy, orx, ory, irx, iry)
  for y = cy - ory - 1, cy + ory + 1 do
    for x = CX - orx - 1, CX + orx + 1 do
      local dout = ((x - CX) / orx) ^ 2 + ((y - cy) / ory) ^ 2
      local din  = ((x - CX) / irx) ^ 2 + ((y - cy) / iry) ^ 2
      if dout <= 1.0 and din > 1.0 then
        -- la luz cae desde arriba-izquierda: el borde superior del anillo brilla
        local vt = 3
        if (y - cy) / ory < -0.45 then vt = 2 end
        if (y - cy) / ory > 0.45 then vt = 4 end
        if (x - CX) / orx < -0.55 then vt = vt - 1 end
        local n = hash(x, y)
        if n > 0.84 then vt = vt - 1 elseif n < 0.16 then vt = vt + 1 end
        put(b, x, y, STONE[clampi(vt, 1, 5)])
      end
    end
  end
end

----------------------------------------------------------------------
-- post-proceso
----------------------------------------------------------------------
local function outline(b)
  local marks = {}
  for y = BUFTOP, H - 1 do
    for x = 0, W - 1 do
      if b[y][x] == nil then
        local hit = false
        for dy = -1, 1 do
          for dx = -1, 1 do
            if not (dx == 0 and dy == 0) and get(b, x + dx, y + dy) ~= nil then hit = true end
          end
        end
        if hit then marks[#marks + 1] = { x, y } end
      end
    end
  end
  for _, p in ipairs(marks) do put(b, p[1], p[2], OUT) end
end

local function aura(b, cx, cy, r, col, a0)
  for y = cy - r, cy + r do
    for x = cx - r, cx + r do
      local d = math.sqrt((x - cx) ^ 2 + ((y - cy) * 1.15) ^ 2)
      if d <= r and get(b, x, y) == nil then
        local a = math.floor(a0 * (1 - d / r))
        if a > 6 then put(b, x, y, { col[1], col[2], col[3], a }) end
      end
    end
  end
end

local function contactShadow(b, cy, rx, ry)
  for y = cy - ry, cy + ry do
    for x = CX - rx, CX + rx do
      local d = ((x - CX) / rx) ^ 2 + ((y - cy) / ry) ^ 2
      if d <= 1.0 and get(b, x, y) == nil then
        put(b, x, y, { 30, 20, 40, math.floor(96 * (1 - d * 0.7)) })
      end
    end
  end
end

----------------------------------------------------------------------
-- TOPS (van sobre pedestal + collar)
----------------------------------------------------------------------

-- TORRETA DE ESCARCHA
local function topFrost(b)
  shard(b, 23, 16, 28, 4, ICE)
  shard(b, 41, 19, 30, 4, ICE)
  shard(b, 27, 22, 31, 3, ICE)
  shard(b, CX, 3, 31, 7, ICE)
  for _, p in ipairs({ {24,30},{25,31},{39,31},{40,31},{20,29},{45,31},{22,30},{43,32} }) do
    put(b, p[1], p[2], ICE[2])
  end
  for _, ic in ipairs({ { 24, 36, 4 }, { 29, 36, 3 }, { 35, 36, 5 }, { 40, 36, 3 } }) do
    for i = 0, ic[3] - 1 do
      put(b, ic[1], ic[2] + i, (i < ic[3] - 2) and ICE[2] or ICE[3])
      if i < ic[3] - 2 then put(b, ic[1] - 1, ic[2] + i, ICE[1]) end
    end
  end
  for _, p in ipairs({ {13,12},{50,16},{16,24},{48,26},{11,20} }) do
    put(b, p[1], p[2], ICE.w)
    put(b, p[1] - 1, p[2], ICE[2]); put(b, p[1] + 1, p[2], ICE[2])
    put(b, p[1], p[2] - 1, ICE[2]); put(b, p[1], p[2] + 1, ICE[2])
  end
end

-- MORTERO ARCANO
local function topMortar(b)
  local HW = { [11]=13,[12]=13,[13]=12,[14]=11,[15]=10,[16]=10,[17]=9,[18]=9,[19]=9,[20]=8,
               [21]=8,[22]=8,[23]=8,[24]=8,[25]=8,[26]=8,[27]=9,[28]=10,[29]=10 }
  local function bodyHw(y) return HW[y] or 8 end
  for y = 11, 29 do
    local hw = bodyHw(y)
    for x = CX - hw, CX + hw do
      local u = (x - CX) / hw
      local c
      if u < -0.80 then c = BRONZE[2]
      elseif u < -0.42 then c = BRONZE.w
      elseif u < 0.06 then c = BRONZE[1]
      elseif u < 0.52 then c = BRONZE[2]
      else c = BRONZE[3] end
      put(b, x, y, c)
    end
  end
  -- bulones de anclaje: discos redondos simetricos
  for _, side in ipairs({ -1, 1 }) do
    local bx, by = CX + side * 10, 20
    for y = by - 3, by + 3 do
      for x = bx - 3, bx + 3 do
        local d = math.sqrt((x - bx) ^ 2 + (y - by) ^ 2)
        if d <= 2.6 then
          local c
          if d > 1.9 then c = GOLD[3]
          elseif (x - bx) + (y - by) < -1 then c = GOLD.w
          elseif (x - bx) + (y - by) < 1 then c = GOLD[1]
          else c = GOLD[2] end
          if d < 1.2 then c = { 58, 38, 20, 255 } end
          put(b, x, y, c)
        end
      end
    end
  end
  for _, by in ipairs({ 27 }) do
    for y = by, by + 1 do
      local hw = bodyHw(y) + 1
      for x = CX - hw, CX + hw do
        local u = (x - CX) / hw
        local c
        if y == by then c = (u < -0.40) and GOLD.w or ((u < 0.35) and GOLD[1] or GOLD[2])
        else c = (u < -0.40) and GOLD[1] or ((u < 0.35) and GOLD[2] or GOLD[3]) end
        put(b, x, y, c)
      end
      if y == by then for _, rx in ipairs({ -6, -2, 2, 6 }) do put(b, CX + rx, y, GOLD.w) end end
    end
  end
  for _, p in ipairs({ {29,24},{30,25},{31,24},{33,24},{34,25},{35,24},{32,25},{32,23} }) do
    put(b, p[1], p[2], ARC[2])
  end
  local ecy, erx, ery = 11, 13, 4.6
  local irx, iry = 9.0, 3.2
  for y = 4, 18 do
    for x = CX - 16, CX + 16 do
      local d = ((x - CX) / erx) ^ 2 + ((y - ecy) / ery) ^ 2
      if d <= 1.0 then
        local di = ((x - CX) / irx) ^ 2 + ((y - ecy) / iry) ^ 2
        if di <= 1.0 then
          local gd = math.sqrt(((x - CX) / 5.8) ^ 2 + ((y - (ecy + 1.4)) / 2.0) ^ 2)
          local c
          if gd < 0.34 then c = ARC.w
          elseif gd < 0.62 then c = ARC[1]
          elseif gd < 0.92 then c = ARC[2]
          elseif gd < 1.25 then c = { 74, 44, 104, 255 }
          else c = { 32, 20, 44, 255 } end
          if (y - ecy) / iry < -0.42 then c = { 26, 16, 38, 255 } end
          put(b, x, y, c)
        else
          local ang = math.atan(y - ecy, (x - CX) * 0.34)
          local c
          if ang < -1.9 or ang > 2.5 then c = BRONZE.w
          elseif ang < -0.6 then c = BRONZE[1]
          elseif ang < 0.9 then c = BRONZE[2]
          else c = BRONZE[3] end
          put(b, x, y, c)
        end
      end
    end
  end
  for _, p in ipairs({ {26,3},{32,1},{38,4},{29,6},{36,7} }) do
    put(b, p[1], p[2], ARC.w); put(b, p[1], p[2] + 1, ARC[2])
  end
end

-- BOBINA TESLA
local function topTesla(b)
  for y = 25, 37 do
    local hw = (y < 31) and 5 or 6
    local phase = (y - 25) % 3
    for x = CX - hw, CX + hw do
      local u = (x - CX) / hw
      local c
      if phase == 0 then
        if u < -0.55 then c = COPPER.w elseif u < 0.10 then c = COPPER[1]
        elseif u < 0.62 then c = COPPER[2] else c = COPPER[3] end
      elseif phase == 1 then
        if u < -0.55 then c = COPPER[1] elseif u < 0.10 then c = COPPER[2] else c = COPPER[3] end
      else
        c = (u < -0.55) and COPPER[2] or { 74, 38, 18, 255 }
      end
      put(b, x, y, c)
    end
  end
  local tcy, trx, try_ = 20, 11, 5.0
  local hrx, hry = 3.0, 1.4
  for y = tcy - 7, tcy + 7 do
    for x = CX - 12, CX + 12 do
      local d = ((x - CX) / trx) ^ 2 + ((y - tcy) / try_) ^ 2
      if d <= 1.0 then
        local dh = ((x - CX) / hrx) ^ 2 + ((y - tcy) / hry) ^ 2
        if dh <= 1.0 then
          put(b, x, y, ((y - tcy) < -0.6) and SILVER[3] or { 38, 28, 52, 255 })
        else
          local ny, nx = (y - tcy) / try_, (x - CX) / trx
          local c
          if ny < -0.55 and nx < 0.25 then c = SILVER.w
          elseif ny < -0.15 then c = SILVER[1]
          elseif ny < 0.35 then c = SILVER[2]
          else c = SILVER[3] end
          if nx > 0.72 then c = SILVER[3] end
          if nx < -0.78 then c = SILVER[1] end
          put(b, x, y, c)
        end
      end
    end
  end
  for y = 12, 16 do
    put(b, CX - 1, y, COPPER[1]); put(b, CX, y, COPPER[2]); put(b, CX + 1, y, COPPER[3])
  end
  for y = 5, 13 do
    for x = CX - 5, CX + 5 do
      if math.sqrt((x - CX) ^ 2 + (y - 9) ^ 2) <= 3.6 then
        local c = SILVER[2]
        if (x - CX) < -1 and (y - 9) < -1 then c = SILVER.w
        elseif (x - CX) < 1 and (y - 9) < 1 then c = SILVER[1]
        elseif (x - CX) > 1 or (y - 9) > 1 then c = SILVER[3] end
        put(b, x, y, c)
      end
    end
  end
  local arcs = {
    { {28,11},{25,13},{26,15},{23,17},{21,16} },
    { {36,11},{39,13},{38,15},{41,17},{43,16} },
    { {30,6},{27,4},{29,2} },
    { {35,6},{38,4},{36,2} },
    { {32,4},{32,2},{31,1} },
  }
  for _, path in ipairs(arcs) do
    for i, p in ipairs(path) do
      put(b, p[1], p[2], (i % 2 == 1) and SPARK.w or SPARK[1])
      if i < #path then
        local q = path[i + 1]
        put(b, math.floor((p[1] + q[1]) / 2), math.floor((p[2] + q[2]) / 2), SPARK[2])
      end
    end
  end
end

-- TROFEO DE ASEDIO: copa de oro con asas (lienzo 64x80 -> el frame desborda arriba)
local function topTrophy(b)
  -- boca de la copa (elipse) + interior en sombra
  local rcy, rrx, rry = -14, 12, 3.4
  for y = rcy - 4, rcy + 4 do
    for x = CX - 13, CX + 13 do
      local d = ((x - CX) / rrx) ^ 2 + ((y - rcy) / rry) ^ 2
      if d <= 1.0 then
        local di = ((x - CX) / (rrx - 2.2)) ^ 2 + ((y - rcy) / (rry - 1.2)) ^ 2
        if di <= 1.0 then put(b, x, y, { 96, 62, 18, 255 })
        else
          local ny = (y - rcy) / rry
          put(b, x, y, (ny < -0.3) and GOLD.w or ((ny < 0.4) and GOLD[1] or GOLD[2]))
        end
      end
    end
  end
  -- cuenco: se estrecha hacia abajo
  local BOWL = { [-13]=12,[-12]=12,[-11]=12,[-10]=11,[-9]=11,[-8]=10,[-7]=10,[-6]=9,
                 [-5]=8,[-4]=8,[-3]=7,[-2]=6,[-1]=5,[0]=4,[1]=4,[2]=3,[3]=3 }
  for y = -13, 3 do
    local hw = BOWL[y]
    for x = CX - hw, CX + hw do
      local u = (x - CX) / hw
      local c
      if u < -0.72 then c = GOLD[2]
      elseif u < -0.34 then c = GOLD.w
      elseif u < 0.14 then c = GOLD[1]
      elseif u < 0.62 then c = GOLD[2]
      else c = GOLD[3] end
      put(b, x, y, c)
    end
  end
  -- asas: arcos simetricos a ambos lados
  for _, side in ipairs({ -1, 1 }) do
    for i = 0, 20 do
      local t = i / 20
      local ax = CX + side * (10 + math.floor(6 * math.sin(math.pi * t) + 0.5))
      local ay = -12 + math.floor(t * 10 + 0.5)
      for k = 0, 1 do
        local c = (side < 0) and ((k == 0) and GOLD.w or GOLD[2]) or ((k == 0) and GOLD[1] or GOLD[3])
        put(b, ax + side * k, ay, c)
      end
    end
  end
  -- gema arcana en el frente del cuenco
  for _, p in ipairs({ {CX,-8},{CX-1,-7},{CX,-7},{CX+1,-7},{CX,-6} }) do put(b, p[1], p[2], ARC[1]) end
  put(b, CX, -7, ARC.w)
  -- tallo, nudo y pie
  for y = 4, 13 do
    for x = CX - 2, CX + 2 do
      local u = (x - CX) / 2
      put(b, x, y, (u < -0.4) and GOLD.w or ((u < 0.4) and GOLD[1] or GOLD[3]))
    end
  end
  for y = 14, 17 do
    local hw = (y == 14 or y == 17) and 4 or 5
    for x = CX - hw, CX + hw do
      local u = (x - CX) / hw
      put(b, x, y, (u < -0.45) and GOLD.w or ((u < 0.25) and GOLD[1] or ((u < 0.7) and GOLD[2] or GOLD[3])))
    end
  end
  local FOOT = { [18]=5,[19]=6,[20]=6,[21]=7,[22]=8,[23]=9,[24]=10,[25]=11,[26]=11,[27]=11,[28]=10,[29]=9 }
  for y = 18, 29 do
    local hw = FOOT[y]
    for x = CX - hw, CX + hw do
      local u = (x - CX) / hw
      local c
      if u < -0.62 then c = GOLD.w
      elseif u < 0.10 then c = GOLD[1]
      elseif u < 0.62 then c = GOLD[2]
      else c = GOLD[3] end
      if y == 26 then c = GOLD[3] end   -- moldura
      put(b, x, y, c)
    end
  end
  -- destellos de victoria
  for _, p in ipairs({ {12,-18},{52,-14},{16,-6},{49,-4},{9,-10} }) do
    put(b, p[1], p[2], GOLD.w)
    put(b, p[1] - 1, p[2], GOLD[1]); put(b, p[1] + 1, p[2], GOLD[1])
    put(b, p[1], p[2] - 1, GOLD[1]); put(b, p[1], p[2] + 1, GOLD[1])
  end
end

----------------------------------------------------------------------
-- OBJETOS DE SUELO (cenital puro, sin pedestal)
----------------------------------------------------------------------

-- TRAMPA DE PUAS: placa circular con fauces de acero
local function drawSpikeTrap(b)
  local cy = 34
  local orx, ory, irx, iry = 26, 20, 18, 13
  -- foso interior
  for y = cy - iry - 1, cy + iry + 1 do
    for x = CX - irx - 1, CX + irx + 1 do
      if ((x - CX) / irx) ^ 2 + ((y - cy) / iry) ^ 2 <= 1.0 then
        local n = hash(x, y)
        put(b, x, y, (n > 0.88) and { 52, 36, 62, 255 } or { 34, 24, 44, 255 })
      end
    end
  end
  stoneRing(b, cy, orx, ory, irx, iry)
  -- fauces: dos hileras de dientes que se cierran hacia el centro
  for _, dir in ipairs({ -1, 1 }) do
    for k = -3, 3 do
      local tx = CX + k * 5
      local u = (tx - CX) / irx
      if math.abs(u) < 0.94 then
        local edge = cy + dir * iry * math.sqrt(1 - u * u)
        -- puas triangulares: base ancha en la mandibula, punta de 1px al centro
        local len = 9 - math.abs(k)
        if dir > 0 then len = len - 1 end              -- fauce inferior algo mas corta
        for i = 0, len - 1 do
          local t = i / (len - 1)
          local hw = math.floor((1 - t) * 2.4 + 0.5)
          local yy = edge - dir * i
          for x = tx - hw, tx + hw do
            local c
            if hw == 0 then c = STEEL.w
            elseif x < tx then c = STEEL[1]
            elseif x == tx then c = STEEL[2]
            else c = STEEL[4] end
            if i == 0 then c = STEEL[5] end            -- raiz encajada en la mandibula
            put(b, x, yy, c)
          end
          -- filo iluminado a lo largo de la pua
          if hw > 0 then put(b, tx - hw, yy, STEEL.w) end
        end
      end
    end
  end
  -- placa de presion central
  for y = cy - 5, cy + 5 do
    for x = CX - 8, CX + 8 do
      local d = ((x - CX) / 7.5) ^ 2 + ((y - cy) / 4.6) ^ 2
      if d <= 1.0 then
        local c
        if d > 0.78 then c = STEEL[4]
        elseif (y - cy) < -1 then c = STEEL[1]
        elseif (y - cy) < 2 then c = STEEL[2]
        else c = STEEL[3] end
        put(b, x, y, c)
      end
    end
  end
  local glyph = { ".#.", "###", ".#." }
  for r = 1, 3 do
    for c = 1, 3 do
      if glyph[r]:sub(c, c) == "#" then put(b, CX - 2 + c, cy - 2 + r, ARC[1]) end
    end
  end
end

-- TRAMPA DE FUEGO: placa rúnica con brasas y llamas
local function drawFireTrap(b)
  local cy = 34
  local orx, ory, irx, iry = 26, 20, 18, 13
  -- lecho de brasas: oscuro con vetas de lava
  for y = cy - iry - 1, cy + iry + 1 do
    for x = CX - irx - 1, CX + irx + 1 do
      local d = ((x - CX) / irx) ^ 2 + ((y - cy) / iry) ^ 2
      if d <= 1.0 then
        local n = hash(x, y)
        local c
        if d < 0.30 then c = FIRE[2]
        elseif d < 0.52 then c = FIRE[3]
        elseif d < 0.74 then c = (n > 0.55) and FIRE[4] or { 74, 34, 30, 255 }
        else c = { 46, 26, 32, 255 } end
        if n > 0.90 and d > 0.30 then c = FIRE[2] end   -- ascuas sueltas
        put(b, x, y, c)
      end
    end
  end
  -- grietas de lava radiales
  for _, ang in ipairs({ 0.4, 1.3, 2.2, 3.3, 4.1, 5.2 }) do
    for r = 4, 17 do
      local x = CX + math.floor(math.cos(ang) * r * 1.0 + 0.5)
      local y = cy + math.floor(math.sin(ang) * r * 0.72 + 0.5)
      if ((x - CX) / irx) ^ 2 + ((y - cy) / iry) ^ 2 <= 1.0 then
        put(b, x, y, (r < 11) and FIRE.w or FIRE[2])
      end
    end
  end
  stoneRing(b, cy, orx, ory, irx, iry)
  -- runas ardientes grabadas en el anillo (4 puntos cardinales)
  local runes = { { CX, cy - 17 }, { CX, cy + 17 }, { CX - 22, cy }, { CX + 22, cy } }
  local glyph = { ".#.", "#.#", ".#." }
  for _, rp in ipairs(runes) do
    for r = 1, 3 do
      for c = 1, 3 do
        if glyph[r]:sub(c, c) == "#" then put(b, rp[1] - 2 + c, rp[2] - 2 + r, FIRE[2]) end
      end
    end
  end
  -- llamas emergiendo
  flame(b, CX, cy + 2, 20, FIRE, -0.3)
  flame(b, CX - 9, cy + 5, 13, FIRE, 0.4)
  flame(b, CX + 9, cy + 4, 14, FIRE, -0.5)
  -- pavesas
  for _, p in ipairs({ {22,10},{42,8},{31,4},{47,16},{18,17} }) do
    put(b, p[1], p[2], FIRE[2]); put(b, p[1], p[2] + 1, FIRE[3])
  end
end

----------------------------------------------------------------------
-- MOBILIARIO / ESTACIONES (frontal, sin pedestal)
----------------------------------------------------------------------

-- FORJA: horno de mamposteria con campana y boca de fuego
local function drawForge(b)
  -- campana / chimenea (trapecio invertido: mas ancha abajo)
  for y = 4, 17 do
    local hw = math.floor(8 + (y - 4) * (21 - 8) / 13 + 0.5)
    for x = CX - hw, CX + hw do
      local u = (x - CX) / hw
      local c
      if u < -0.78 then c = STONE[2]
      elseif u < -0.30 then c = STONE[1]
      elseif u < 0.32 then c = STONE[2]
      elseif u < 0.74 then c = STONE[3]
      else c = STONE[4] end
      if y <= 5 then c = STONE[1] end
      if hash(x, y) > 0.90 then c = STONE[3] end
      put(b, x, y, c)
    end
  end
  -- repisa entre campana y cuerpo
  for y = 18, 20 do
    local hw = 23
    for x = CX - hw, CX + hw do
      local c = (y == 18) and STONE[1] or ((y == 19) and STONE[2] or STONE[4])
      put(b, x, y, c)
    end
  end
  -- cuerpo de ladrillo
  for y = 21, 53 do
    local hw = 21 + math.floor((y - 21) / 16)
    for x = CX - hw, CX + hw do
      local row = math.floor((y - 21) / 5)
      local off = (row % 2 == 0) and 0 or 6
      local mortar = ((y - 21) % 5 == 0) or ((x + off) % 12 == 0)
      local u = (x - CX) / hw
      local c
      if mortar then c = STONE[3]
      elseif u < -0.72 then c = BRICK[3]
      elseif u < -0.20 then c = BRICK.w
      elseif u < 0.34 then c = BRICK[1]
      elseif u < 0.76 then c = BRICK[2]
      else c = BRICK[3] end
      if not mortar and hash(x, y) > 0.88 then c = BRICK[3] end
      put(b, x, y, c)
    end
  end
  -- zocalo
  for y = 54, 57 do
    local hw = (y < 57) and 23 or 21
    for x = CX - hw, CX + hw do
      stoneAt(b, x, y, CX, hw, (y == 54) and 3 or 4)
    end
  end
  -- boca del horno: arco con fuego
  local ax, atop, abot, ahw = CX, 28, 48, 12
  for y = atop, abot do
    local hw = ahw
    if y < atop + ahw then
      local dy = atop + ahw - y
      hw = math.floor(math.sqrt(math.max(ahw * ahw - dy * dy, 0)) + 0.5)
    end
    for x = ax - hw, ax + hw do
      -- jambas de piedra
      if x <= ax - hw + 1 or x >= ax + hw - 1 or y >= abot - 1 then
        put(b, x, y, STONE[4])
      else
        put(b, x, y, { 30, 18, 26, 255 })
      end
    end
  end
  -- carbon y llamas dentro de la boca
  for y = 41, 47 do
    for x = ax - 10, ax + 10 do
      local d = ((x - ax) / 10) ^ 2 + ((y - 46) / 6) ^ 2
      if d <= 1.0 then
        local n = hash(x, y)
        put(b, x, y, (d < 0.35) and FIRE[2] or ((n > 0.5) and FIRE[3] or FIRE[4]))
      end
    end
  end
  flame(b, ax, 45, 14, FIRE, -0.25)
  flame(b, ax - 6, 46, 9, FIRE, 0.5)
  flame(b, ax + 6, 46, 10, FIRE, -0.5)
  -- chispas subiendo por la campana
  for _, p in ipairs({ {28,24},{36,22},{31,17},{34,12},{29,8} }) do
    put(b, p[1], p[2], FIRE[2]); put(b, p[1] + 1, p[2] + 1, FIRE[3])
  end
  -- yunque grabado en el frontal (identifica la estacion)
  for _, p in ipairs({ {26,24},{27,24},{28,24},{36,24},{37,24},{38,24} }) do
    put(b, p[1], p[2], STONE[1])
  end
end

-- ESCRITORIO 32x32: tablero + cajones + patas, todo de frente
local function drawDesk(b)
  local function wood(x, y, hw, cx, dark)
    local u = (x - cx) / hw
    local c
    if u < -0.74 then c = WOOD[3]
    elseif u < -0.22 then c = WOOD.w
    elseif u < 0.30 then c = WOOD[1]
    elseif u < 0.76 then c = WOOD[2]
    else c = WOOD[3] end
    if dark then c = WOOD[(c == WOOD.w) and 1 or 3] end
    if hash(x, y * 3) > 0.90 then c = WOOD[3] end   -- veta
    return c
  end
  -- tablero
  for y = 8, 12 do
    for x = 1, 30 do
      local c = wood(x, y, 15, 15.5, false)
      if y == 8 then c = WOOD.w end
      if y == 12 then c = WOOD[4] end
      put(b, x, y, c)
    end
  end
  -- cuerpo con dos cajones
  for y = 13, 25 do
    for x = 4, 27 do
      put(b, x, y, wood(x, y, 12, 15.5, true))
    end
  end
  for _, dy in ipairs({ 14, 20 }) do
    for y = dy, dy + 4 do
      for x = 6, 25 do
        local c = (y == dy) and WOOD[1] or ((y == dy + 4) and WOOD[4] or WOOD[2])
        put(b, x, y, c)
      end
    end
    -- tirador de laton centrado
    for x = 13, 18 do put(b, x, dy + 2, GOLD[1]) end
    put(b, 13, dy + 2, GOLD.w); put(b, 18, dy + 2, GOLD[3])
  end
  -- patas
  for y = 26, 29 do
    for _, lx in ipairs({ 4, 24 }) do
      for x = lx, lx + 3 do
        put(b, x, y, (x == lx) and WOOD[2] or ((x == lx + 3) and WOOD[4] or WOOD[3]))
      end
    end
  end
  -- tintero y pergamino sobre el tablero
  for y = 5, 7 do for x = 8, 11 do put(b, x, y, ARC[2]) end end
  put(b, 9, 5, ARC.w); put(b, 8, 7, { 60, 38, 90, 255 })
  for y = 5, 7 do for x = 19, 24 do put(b, x, y, STONE[1]) end end
  put(b, 20, 6, STONE[3]); put(b, 22, 6, STONE[3])
end

----------------------------------------------------------------------
-- render
----------------------------------------------------------------------
local function render(name, o)
  W  = o.w or 64
  H  = o.frameH or 64
  CX = math.floor(W / 2)
  local canvasH = o.h or 64
  local yoff = canvasH - H

  local b = newbuf()
  if o.pedestal then
    drawPedestal(b, o.rune)
    drawCollar(b, o.collar, o.gem)
  end
  o.top(b)
  outline(b)
  if o.glow then aura(b, o.glow[1], o.glow[2], o.glow[3], o.glow[4], o.glow[5]) end
  if o.shadow then contactShadow(b, o.shadow[1], o.shadow[2], o.shadow[3]) end

  local spr = Sprite(W, canvasH, ColorMode.RGB)
  spr.filename = name
  local cel = spr.cels[1]
  local img = cel.image
  img:clear(0)
  for y = BUFTOP, H - 1 do
    local cy = y + yoff
    if cy >= 0 and cy < canvasH then
      for x = 0, W - 1 do
        local c = b[y][x]
        if c then
          img:drawPixel(x - cel.position.x, cy - cel.position.y,
            app.pixelColor.rgba(c[1], c[2], c[3], c[4] or 255))
        end
      end
    end
  end
  spr.layers[1].name = "art"
  spr:saveAs(ARTDIR .. name .. ".aseprite")
  spr:saveCopyAs(OUTDIR .. "new_" .. name .. ".png")
  spr:close()
  print("ok " .. name .. " " .. W .. "x" .. canvasH)
end

-- collar dorado en todo el set (igual que la torreta arcana aprobada = coherencia)
render("siege_frost_turret", { top = topFrost,  pedestal = true, rune = ICE[2],   collar = GOLD,   gem = ICE,
                               glow = { 32, 16, 20, ICE[3], 78 },  shadow = { 58, 15, 3 } })
render("siege_mortar",       { top = topMortar, pedestal = true, rune = ARC[2],   collar = GOLD,   gem = ARC,
                               glow = { 32, 13, 16, ARC[2], 74 },  shadow = { 58, 15, 3 } })
render("siege_tesla",        { top = topTesla,  pedestal = true, rune = SPARK[2], collar = COPPER, gem = SPARK,
                               glow = { 32, 14, 20, SPARK[2], 82 }, shadow = { 58, 15, 3 } })
render("siege_trophy",       { top = topTrophy, pedestal = true, rune = GOLD[1],  collar = GOLD,   gem = ARC,
                               h = 80, glow = { 32, -6, 22, GOLD[1], 70 }, shadow = { 58, 15, 3 } })
render("siege_trap",         { top = drawSpikeTrap })
render("siege_fire_trap",    { top = drawFireTrap, glow = { 32, 30, 26, FIRE[3], 92 } })
render("ws_forja",           { top = drawForge, glow = { 32, 45, 18, FIRE[3], 70 } })
render("desk",               { top = drawDesk, w = 32, h = 32, frameH = 32, shadow = { 30, 13, 2 } })
print("done")
