// jobtread/budget_builder.js
// DM Construction Services
// ─────────────────────────────────────────────────────────────────────────────
// Bulk budget line item builder for JobTread jobs (Node.js version).
//
// Usage:
//   node budget_builder.js --job-id JOB_ID --file line_items.json
//   node budget_builder.js --job-id JOB_ID --file line_items.json --dry-run
// ─────────────────────────────────────────────────────────────────────────────

const fs   = require("fs");
const path = require("path");
const config = require("../config/jobtread_config");

const COST_TYPE_MAP = {
  materials:     config.costTypes.materials,
  material:      config.costTypes.materials,
  subcontractor: config.costTypes.subcontractor,
  labor:         config.costTypes.subcontractor,
  sub:           config.costTypes.subcontractor,
};

const ADD_BUDGET_ITEM_MUTATION = `
  mutation AddBudgetItem(
    $jobId: ID!,
    $name: String!,
    $groupName: String,
    $subgroupName: String,
    $costTypeId: ID,
    $quantity: Float,
    $unit: String,
    $unitCost: Float,
    $unitPrice: Float,
    $notes: String
  ) {
    createJobCostItem(input: {
      jobId: $jobId
      name: $name
      groupName: $groupName
      subgroupName: $subgroupName
      costTypeId: $costTypeId
      quantity: $quantity
      unit: $unit
      unitCost: $unitCost
      unitPrice: $unitPrice
      notes: $notes
      simpleSelections: false
    }) {
      id
      name
    }
  }
`;

async function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

async function addLineItem(jobId, item, dryRun = false) {
  const costTypeKey = (item.cost_type || "materials").toLowerCase();
  const costTypeId  = COST_TYPE_MAP[costTypeKey] || config.costTypes.materials;

  const variables = {
    jobId,
    name:         item.name,
    groupName:    item.group || "",
    subgroupName: item.subgroup || "",
    costTypeId,
    quantity:     parseFloat(item.quantity ?? 1),
    unit:         item.unit || "LS",
    unitCost:     parseFloat(item.unit_cost ?? 0),
    unitPrice:    parseFloat(item.unit_price ?? 0),
    notes:        item.notes || "",
  };

  if (dryRun) {
    console.log(`  [DRY RUN] Would add: ${item.name} | $${variables.unitCost} cost / $${variables.unitPrice} sell`);
    return { dryRun: true, name: item.name };
  }

  const response = await fetch(config.apiUrl, {
    method:  "POST",
    headers: config.getHeaders(),
    body:    JSON.stringify({ query: ADD_BUDGET_ITEM_MUTATION, variables }),
  });

  const result = await response.json();

  if (result.errors) {
    throw new Error(`GraphQL error: ${JSON.stringify(result.errors)}`);
  }

  return result?.data?.createJobCostItem;
}

function calculateTotals(lineItems) {
  const totalCost  = lineItems.reduce((sum, i) => sum + (parseFloat(i.unit_cost  ?? 0) * parseFloat(i.quantity ?? 1)), 0);
  const totalPrice = lineItems.reduce((sum, i) => sum + (parseFloat(i.unit_price ?? 0) * parseFloat(i.quantity ?? 1)), 0);
  const gpm        = totalPrice ? (totalPrice - totalCost) / totalPrice : 0;

  return {
    totalCost:   +totalCost.toFixed(2),
    totalPrice:  +totalPrice.toFixed(2),
    grossProfit: +(totalPrice - totalCost).toFixed(2),
    gpmPct:      +(gpm * 100).toFixed(2),
  };
}

async function buildBudget(jobId, lineItems, { dryRun = false, delay = 300 } = {}) {
  console.log(`\n${dryRun ? "[DRY RUN] " : ""}Building budget for Job ID: ${jobId}`);
  console.log(`Total line items: ${lineItems.length}\n`);

  const success = [], failed = [];

  for (let i = 0; i < lineItems.length; i++) {
    const item = lineItems[i];
    try {
      await addLineItem(jobId, item, dryRun);
      success.push(item.name);
      console.log(`  ✓ [${i + 1}/${lineItems.length}] ${item.name}`);
    } catch (err) {
      failed.push({ name: item.name, error: err.message });
      console.log(`  ✗ [${i + 1}/${lineItems.length}] FAILED: ${item.name} — ${err.message}`);
    }

    if (!dryRun) await sleep(delay);
  }

  console.log(`\n── Summary ──────────────────────────────`);
  console.log(`  ✓ Success: ${success.length}`);
  console.log(`  ✗ Failed:  ${failed.length}`);

  if (failed.length) {
    console.log("\nFailed items:");
    failed.forEach(f => console.log(`  - ${f.name}: ${f.error}`));
  }

  return { success, failed };
}

// ── CLI ───────────────────────────────────────────────────────────────────────
if (require.main === module) {
  const args    = process.argv.slice(2);
  const jobId   = args[args.indexOf("--job-id") + 1];
  const file    = args[args.indexOf("--file") + 1];
  const dryRun  = args.includes("--dry-run");
  const delay   = args.includes("--delay") ? parseInt(args[args.indexOf("--delay") + 1]) : 300;

  if (!jobId || !file) {
    console.error("Usage: node budget_builder.js --job-id JOB_ID --file line_items.json [--dry-run]");
    process.exit(1);
  }

  const lineItems = JSON.parse(fs.readFileSync(file, "utf8"));
  const totals    = calculateTotals(lineItems);

  console.log(`\n── Budget Preview ───────────────────────`);
  console.log(`  Total Cost:   $${totals.totalCost.toLocaleString()}`);
  console.log(`  Total Price:  $${totals.totalPrice.toLocaleString()}`);
  console.log(`  Gross Profit: $${totals.grossProfit.toLocaleString()}`);
  console.log(`  GPM:          ${totals.gpmPct}%`);

  buildBudget(jobId, lineItems, { dryRun, delay }).catch(console.error);
}

module.exports = { addLineItem, buildBudget, calculateTotals };
