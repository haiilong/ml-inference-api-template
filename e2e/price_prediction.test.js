const fetch = require("node-fetch");
const { BASE_URL } = require("./config");

const requestData = {
  feature_a: 0.5,
  feature_b: -0.2,
  feature_c: 1.1,
  feature_d: 0.3,
  flag: true,
};

(async () => {
  const variant = 1; // Standard
  const url = `${BASE_URL}/predict/price?variant=${variant}`;
  const params = {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(requestData),
  };
  try {
    const res = await fetch(url, params);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const result = await res.json();
    if (typeof result.prediction !== "number") {
      throw new Error(`Expected numeric prediction, got: ${JSON.stringify(result)}`);
    }
    console.log("PASS", result);
    process.exit(0);
  } catch (err) {
    console.error("FAIL", err);
    process.exit(1);
  }
})();
