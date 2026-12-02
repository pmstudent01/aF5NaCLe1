const http = require("http");
const PORT = process.env.PORT || 4500;
const JSON_HEADER = { "Content-Type": "application/json" };

// In-memory vehicle store
let nextId = 3;
const vehicles = [
  { id: 1, nickName: "The Lisa Marie", vin: "4M2DV11W4RDJ53329", make: "Mercury", model: "Villager", year: "1994", miles: 159864 },
  { id: 2, nickName: "Road Runner", vin: "1HGCM82633A004352", make: "Honda", model: "Accord", year: "2003", miles: 87250 }
];

function readBody(req) {
  return new Promise((resolve) => {
    let raw = "";
    req.on("data", (c) => (raw += c));
    req.on("end", () => {
      try { resolve(raw ? JSON.parse(raw) : {}); } catch (e) { resolve({}); }
    });
  });
}

function send(res, status, payload) {
  res.writeHead(status, JSON_HEADER);
  res.end(payload === undefined ? "" : JSON.stringify(payload));
}

const server = http.createServer(async (req, res) => {
  const method = req.method;
  const path = (req.url || "").split("?")[0].replace(/\/+$/, "") || "/";
  const idMatch = path.match(/^\/vehicles\/([^/]+)$/);

  // @endpoint GET /vehicles
  if (method === "GET" && path === "/vehicles") {
    return send(res, 200, vehicles);
  }

  // @endpoint POST /vehicles
  if (method === "POST" && path === "/vehicles") {
    const b = await readBody(req);
    const vehicle = {
      id: nextId++,
      nickName: b.nickName || "The Lisa Marie",
      vin: b.vin || "4M2DV11W4RDJ53329",
      make: b.make || "Mercury",
      model: b.model || "Villager",
      year: b.year || "1994",
      miles: b.miles !== undefined ? b.miles : 159864
    };
    vehicles.push(vehicle);
    return send(res, 201, vehicle);
  }

  // @endpoint GET /vehicles/:id
  if (method === "GET" && idMatch) {
    const vehicle = vehicles.find((v) => String(v.id) === idMatch[1]);
    if (!vehicle) return send(res, 404, { error: "Vehicle not found" });
    return send(res, 200, vehicle);
  }

  // @endpoint PATCH /vehicles/:id
  if (method === "PATCH" && idMatch) {
    const vehicle = vehicles.find((v) => String(v.id) === idMatch[1]);
    if (!vehicle) return send(res, 404, { error: "Vehicle not found" });
    const b = await readBody(req);
    Object.assign(vehicle, b, { id: vehicle.id });
    return send(res, 200, vehicle);
  }

  // @endpoint DELETE /vehicles/:id
  if (method === "DELETE" && idMatch) {
    const index = vehicles.findIndex((v) => String(v.id) === idMatch[1]);
    if (index === -1) return send(res, 404, { error: "Vehicle not found" });
    vehicles.splice(index, 1);
    res.writeHead(204);
    return res.end();
  }

  return send(res, 404, {
    error: "Endpoint not defined",
    message: `No mock defined for ${method} ${path}`
  });
});

server.listen(PORT, () => console.log(`Vehicle Service Local Mock on port ${PORT}`));
