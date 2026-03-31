// estimating/gpm_calculator.js
// DM Construction Services — GPM Calculator (Node.js)
// ─────────────────────────────────────────────────────────────────────────────

const {
  TARGET_GPM            = 0.30,
  COMMISSION_COST_FACTOR  = 0.1290,
  COMMISSION_PRICE_MARGIN = 0.70,
  TIER_GOOD_GPM           = 0.28,
  TIER_BETTER_GPM         = 0.32,
  TIER_BEST_GPM           = 0.38,
} = (() => {
  try { return require("../config/constants"); } catch { return {}; }
})();

/**
 * Convert cost to sell price at a given GPM.
 * Price = Cost / (1 - GPM)
 */
function costToPrice(cost, gpm) {
  if (gpm >= 1.0) throw new Error("GPM must be less than 1.0");
  return cost / (1 - gpm);
}

/**
 * Calculate GPM from cost and price.
 */
function priceToMargin(cost, price) {
  if (!price) return 0;
  return (price - cost) / price;
}

/**
 * Bake commission into job budget.
 * Commission cost = jobCost × COMMISSION_COST_FACTOR
 * Commission price = commissionCost / COMMISSION_PRICE_MARGIN
 */
function bakeCommission(jobCost) {
  const commissionCost  = jobCost * COMMISSION_COST_FACTOR;
  const commissionPrice = commissionCost / COMMISSION_PRICE_MARGIN;
  return {
    commissionCost:   +commissionCost.toFixed(2),
    commissionPrice:  +commissionPrice.toFixed(2),
    commissionMargin: +(priceToMargin(commissionCost, commissionPrice) * 100).toFixed(1),
  };
}

/**
 * Full job pricing calculation at a given GPM.
 */
function fullCalc(cost, gpm) {
  const price       = costToPrice(cost, gpm);
  const grossProfit = price - cost;
  const commission  = bakeCommission(cost);
  return {
    cost:        +cost.toFixed(2),
    price:       +price.toFixed(2),
    grossProfit: +grossProfit.toFixed(2),
    gpmPct:      +(gpm * 100).toFixed(1),
    commission,
  };
}

/**
 * Generate Good / Better / Best tier pricing from a base cost.
 */
function tierPricing(cost) {
  return {
    Good:   fullCalc(cost, TIER_GOOD_GPM),
    Better: fullCalc(cost, TIER_BETTER_GPM),
    Best:   fullCalc(cost, TIER_BEST_GPM),
  };
}

// ── CLI ───────────────────────────────────────────────────────────────────────
if (require.main === module) {
  const args      = process.argv.slice(2);
  const cost      = args.includes("--cost")   ? parseFloat(args[args.indexOf("--cost") + 1])   : null;
  const price     = args.includes("--price")  ? parseFloat(args[args.indexOf("--price") + 1])  : null;
  const margin    = args.includes("--margin") ? parseFloat(args[args.indexOf("--margin") + 1]) : null;
  const showTiers = args.includes("--tiers");
  const calcMargin = args.includes("--calc-margin");

  const fmt = (n) => `$${n.toLocaleString("en-US", { minimumFractionDigits: 2 })}`;

  console.log("\nDM Construction Services — GPM Calculator\n");

  if (calcMargin && cost && price) {
    const m = priceToMargin(cost, price);
    console.log(`  Cost:         ${fmt(cost)}`);
    console.log(`  Price:        ${fmt(price)}`);
    console.log(`  Gross Profit: ${fmt(price - cost)}`);
    console.log(`  GPM:          ${(m * 100).toFixed(1)}%`);
    if (m < TARGET_GPM) console.log(`  ⚠ WARNING: Below target GPM of ${(TARGET_GPM * 100).toFixed(0)}%`);
  } else if (showTiers && cost) {
    const tiers = tierPricing(cost);
    console.log(`  Base Cost: ${fmt(cost)}\n`);
    for (const [label, r] of Object.entries(tiers)) {
      console.log(`  ── ${label} (${r.gpmPct}% GPM) ─────────────────────────`);
      console.log(`     Cost:             ${fmt(r.cost)}`);
      console.log(`     Sell Price:       ${fmt(r.price)}`);
      console.log(`     Gross Profit:     ${fmt(r.grossProfit)}`);
      console.log(`     Commission Cost:  ${fmt(r.commission.commissionCost)}`);
      console.log(`     Commission Price: ${fmt(r.commission.commissionPrice)}\n`);
    }
  } else if (cost && margin) {
    const r = fullCalc(cost, margin);
    console.log(`  Cost:             ${fmt(r.cost)}`);
    console.log(`  Sell Price:       ${fmt(r.price)}`);
    console.log(`  Gross Profit:     ${fmt(r.grossProfit)}`);
    console.log(`  GPM:              ${r.gpmPct}%`);
    console.log(`  Commission Cost:  ${fmt(r.commission.commissionCost)}`);
    console.log(`  Commission Price: ${fmt(r.commission.commissionPrice)}`);
    if (margin < TARGET_GPM) console.log(`  ⚠ WARNING: Below target GPM of ${(TARGET_GPM * 100).toFixed(0)}%`);
  } else {
    console.log("  Usage:");
    console.log("    node gpm_calculator.js --cost 45000 --margin 0.30");
    console.log("    node gpm_calculator.js --cost 45000 --tiers");
    console.log("    node gpm_calculator.js --cost 45000 --price 64285 --calc-margin");
  }
}

module.exports = { costToPrice, priceToMargin, bakeCommission, fullCalc, tierPricing };
