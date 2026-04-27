const fetch = require("node-fetch");
const { BASE_URL } = require("./config");

const requestData = [
  { item_id: 1, feature_1: 0.1, feature_2: 0.2, feature_3: 0.3, feature_4: 0.4 },
  { item_id: 2, feature_1: -0.5, feature_2: 1.1, feature_3: 0.0, feature_4: 0.7 },
];

(async () => {
  const url = `${BASE_URL}/predict/category`;
  const params = {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(requestData),
  };
  try {
    const res = await fetch(url, params);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const result = await res.json();
    if (!Array.isArray(result) || result.length !== requestData.length) {
      throw new Error(`Expected array of length ${requestData.length}, got: ${JSON.stringify(result)}`);
    }
    for (const row of result) {
      if (
        typeof row.item_id !== "number" ||
        typeof row.predicted_category !== "number" ||
        typeof row.confidence !== "number"
      ) {
        throw new Error(`Bad row shape: ${JSON.stringify(row)}`);
      }
    }
    console.log("PASS", result);
    process.exit(0);
  } catch (err) {
    console.error("FAIL", err);
    process.exit(1);
  }
})();
