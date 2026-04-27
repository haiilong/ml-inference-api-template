import http from "k6/http";
import { check, sleep } from "k6";
import { Rate } from "k6/metrics";

export const errorRate = new Rate("errors");

export let options = {
  stages: [
    { duration: "30s", target: 10 },
    { duration: "1m", target: 20 },
    { duration: "30s", target: 50 },
    { duration: "2m", target: 50 },
    { duration: "30s", target: 0 },
  ],
  thresholds: {
    http_req_duration: ["p(95)<1000"],
    http_req_failed: ["rate<0.1"],
    errors: ["rate<0.1"],
  },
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
  const success = check(response, {
    "status is 200": (r) => r.status === 200,
    "response time < 1000ms": (r) => r.timings.duration < 1000,
    "response has prediction": (r) => {
      try {
        return JSON.parse(r.body).hasOwnProperty("prediction");
      } catch {
        return false;
      }
    },
    "prediction is a number": (r) => {
      try {
        return typeof JSON.parse(r.body).prediction === "number";
      } catch {
        return false;
      }
    },
  });
  errorRate.add(!success);
  sleep(1);
}

export function setup() {
  const healthResponse = http.get(`${BASE_URL}/health`);
  if (healthResponse.status !== 200) {
    throw new Error(`Health check failed: ${healthResponse.status}`);
  }
  console.log("Health check passed - server is ready");
}

export function teardown() {
  console.log("Load test completed");
}
