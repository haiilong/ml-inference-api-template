import http from "k6/http";
import { check, sleep } from "k6";

export let options = {
  vus: 10,
  duration: "30s",
};

const BASE_URL = "http://localhost:8000";

const requestData = {
  feature_a: 0.5,
  feature_b: -0.2,
  feature_c: 1.1,
  feature_d: 0.3,
  flag: true,
};

export default function () {
  const variant = 1;
  const url = `${BASE_URL}/predict/price?variant=${variant}`;
  const params = {
    headers: { "Content-Type": "application/json" },
  };
  const response = http.post(url, JSON.stringify(requestData), params);
  check(response, {
    "status is 200": (r) => r.status === 200,
    "has prediction": (r) => JSON.parse(r.body).hasOwnProperty("prediction"),
  });
  sleep(1);
}
