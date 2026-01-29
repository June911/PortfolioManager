# Defillama - Tvl

**Pages:** 8

---

## Oracles TVS

**URL:** llms-txt#oracles-tvs

**Contents:**
- Methodology
- Oracle to Blockchain Assignment
  - Explanation of oraclesBreakdown
- How to Add a New Oracle to DefiLlama

Our TVS methodology is guided by the principle: "If the oracle malfunctions, would assets be lost?"

**Total Value Secured (TVS)** is a metric used to calculate the value secured by each oracle. It estimates the potential financial loss in case an oracle malfunctions or reports incorrect data. The TVS for an oracle is determined by summing the Total Value Locked (TVL) of all protocols dependent on that oracle, which would be susceptible to loss if the oracle fails.

* **Primary Calculation**:
  * TVS is calculated by aggregating the TVL of all protocols that rely on a specific oracle.
  * If an oracle failure would result in loss of funds in a protocol, that protocol's TVL is added to the oracle's TVS.
* **Edge Cases**:
  * **Protocols Using Multiple Oracles**:
    * If the failure of any oracle used by a protocol could cause a total TVL loss, the full protocol TVL is added to the TVS of all involved oracles.
    * Example: Euler uses Chainlink and Uniswap v3 TWAPs for pricing different assets. A failure in either oracle could lead to the protocol being drained. Thus, Euler's TVL is included in the TVS of both Chainlink and Uniswap TWAPs.
  * **Different Oracles for Different Chains**:
    * TVL on each chain is attributed to the oracle used on that chain.
    * Example: If a protocol uses Chainlink on Ethereum and Switchboard on Solana, Ethereum's TVL counts towards Chainlink, and Solana's TVL counts towards Switchboard.
  * **Partial Oracle Usage**:
    * If an oracle secures only a small portion of a protocol (e.g., 5% of TVL), and a hack of the oracle won't lead to >50% TVL loss, that oracle is not counted.
    * These cases are rare and generally negligible (<0.1% effect on TVS numbers).
  * **Failover Mechanisms**:
    * For protocols with failover oracles, the primary question remains: *If the failover oracle malfunctioned, would assets be lost?*
    * If assets are unaffected by the failover oracle's failure, its TVS is not impacted. Loss occurs only if both the primary and failover oracles fail simultaneously.
* **Exclusions**:
  * **Centralized Exchanges (CEXs)**:
    * Oracles used in CEXs, such as index price feeds for perpetuals, are excluded from TVS due to:
      1. Aggregation with multiple data sources (e.g., spot prices from other CEXs).
      2. Fail-safes in place (e.g., withdrawal rate limits, rollback of positions in case of manipulation).

## Oracle to Blockchain Assignment

### Explanation of oraclesBreakdown

Use the `oraclesBreakdown` field to declare how your protocol uses oracles.

⚠️ **Do not use `oracles` or `oraclesByChain` — they are deprecated.**

Add the `oraclesBreakdown` field to your protocol entry in `data.ts`, `data1.ts`, `data2.ts`, `data3.ts` or `data4.ts` in the DefiLlama Server repo.

**Supported type values:**

* **"Primary"**: Main oracle that secures >50% of TVL. If compromised, a majority of funds would be at risk.
* **"Secondary"**: Actively used oracle that secures <50% of TVL.
* **"Fallback"**: Not used under normal conditions; used only if primary/secondary fails.
* **"Aggregator"**: Used alongside other oracles in a combined feed (e.g., median across 3 sources). Failure alone does not cause TVL loss.
* **"RNG"**: Used for randomness only (e.g., in games or lottery apps). No TVL is at risk.
* **"Reference"**: Used for price display or off-chain quoting. Not directly used for critical protocol operations that would result in TVL loss if the oracle fails.

* `name`: Name of the oracle provider (e.g., Chainlink, Pyth).
* `type`: Oracle classification as defined above.
* `proof`: At least one link (docs, code, or audit) showing the oracle integration.

* `startDate` / `endDate`: Use these to indicate the active period (format: YYYY-MM-DD).\
  If `startDate` is not provided, we assume the oracle has been active since the protocol's launch.
* `chains`: List of chain slugs from [`normalizeChain.ts`](https://github.com/DefiLlama/defillama-server/blob/master/defi/src/utils/normalizeChain.ts), with optional start/end dates per chain.\
  If `chains` is not specified, we assume the oracle is used on **all chains** where the protocol is live. This structured format ensures accurate attribution of TVL to oracles based on actual usage and risk exposure.

## How to Add a New Oracle to DefiLlama

To add a new oracle to DefiLlama, follow these steps:

#### 1. **Identify a Protocol Using the Oracle**

* Find a protocol that uses the oracle and is tracked by DefiLlama. If it's not yet tracked, let us know on Discord.

#### 2. **Edit the Appropriate File**

* Locate the appropriate `data.ts`, `data1.ts`, `data2.ts`, `data3.ts` or `data4.ts` file in the [DefiLlama Server repository](https://github.com/DefiLlama/defillama-server/blob/master/defi/src/protocols/).
* Add or update the protocol entry using the `oraclesBreakdown` format.

#### 3. **Include the Following in Your Pull Request**

When submitting your changes, include answers to the following questions in your pull request description:

* **Oracle Provider(s)**: Specify the oracle(s) used (e.g., Chainlink, Band, API3, TWAP, etc.).
* **Implementation Details**: Briefly describe how the oracle is integrated into your project.
* **Documentation/Proof**: Provide links to documentation or other resources that verify the oracle's usage.
* **Failure Scenario & Loss Quantification** *(for non-price oracles)*: Describe a realistic scenario in which your oracle provides incorrect, stale, or manipulated non-price data. How would such a malfunction lead to on-chain asset loss or protocol malfunction, and what is the estimated TVL at risk under that scenario?

#### 4. **Submit a Pull Request**

* Open a PR in the [DefiLlama GitHub repository](https://github.com/DefiLlama/defillama-server/).
* Clearly describe the protocol(s) updated and the oracle usage.
* Include all necessary references and documentation.

**Examples:**

Example 1 (javascript):
```javascript
oraclesBreakdown: [
  {
    name: "Chainlink",
    type: "Primary",
    proof: ["https://docs.yourprotocol.com/oracles"],
    startDate: "2023-01-01",
    chains: [
      { chain: "ethereum" },
      { chain: "polygon", startDate: "2023-03-01" },
    ]
  },
  {
    name: "RedStone",
    type: "Fallback",
    proof: ["https://github.com/yourprotocol/contracts/blob/main/RedstoneOracle.sol"]
  },
  {
    name: "AnotherOracle",
    type: "RNG",
    proof: ["https://docs.yourprotocol.com/randomness"]
  }
]
```

---

## Protocol Files

**URL:** llms-txt#protocol-files

Continuing with the Liquity example...

Protocol files each export a `Protocol` object (line 55) which contains these properties:

* Each distinct section of token allocation, function | function\[], required:

These sections can take on whatever keys are required. These keys will be used to label the chart on our UI, so please make them readable and nice to look at. The value for each chart section key will usually either be a `manual....()` or `manual....()[]` (more info [on the next page](https://docs.llama.fi/list-your-project/emissions-dashboard/emission-sections)). For example, the Liquity adapter has:

* Stability Pool rewards
  * Uniswap LPs
  * Endowment
  * Team and advisors
  * Service providers
  * Investors.
* notes, string\[], optional:

Anything you think DefiLlama users should know about the emissions data. Maybe you made an assumption somewhere, or have excluded certain allocations because they were impossible to quantify.
* token, string, required:

The token address, preferably on the chain it was first deployed.
* sources, string\[], required:

Links to wherever you got the data. Official protocol docs are preferred, but discord servers etc can also be used if needed.
* ProtocolIds, string\[], required:

Please leave this as an empty array (`[]`) and the DefiLlama team will complete this for you.

---

## Staking and Pool2

**URL:** llms-txt#staking-and-pool2

The stakings and pool2 functions make it really simple to add any native token TVL.

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/bitpif/index.js>" %}
Example Stakings Adapter
{% endembed %}

If your protocol token isn't on GitHub, you can estimate the USD value of the token using stakingPriceLP. This function will use uniV2 pool weights we determine the value of the staked tokens. (NB: there must be a Uni V2 pool with your coin in, which has significant liquidity. Otherwise the price oracle will be unreliable and vulnerable to manipulation.)

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/corgiswap.js>" %}
Example Price From LP Adapter
{% endembed %}

**Examples:**

Example 1 (unknown):
```unknown
const { stakings } = require("../helper/staking");
const { pool2s } = require("../helper/pool2");
```

Example 2 (unknown):
```unknown
const { stakingPricedLP } = require("../helper/staking");
```

---

## Function Reference

**URL:** llms-txt#function-reference

**Contents:**
- Available Metrics
- Core Functions
  - DEFILLAMA
  - DEFILLAMA\_HISTORICAL
  - DEFILLAMA\_INFO
- Utility Functions
  - DEFILLAMA\_METRICS
- **Returns:** 2-column array with metric names and descriptions
  - DEFILLAMA\_CHAINS
  - DEFILLAMA\_PROTOCOLS

| Metric            | Description                          |
| ----------------- | ------------------------------------ |
| `tvl`             | Total Value Locked                   |
| `borrows`         | Total borrowed amounts               |
| `fees`            | Protocol fees                        |
| `revenue`         | Protocol revenue                     |
| `holders-revenue` | Revenue distributed to token holders |
| `volume`          | DEX trading volume                   |
| `perps`           | Perpetuals trading volume            |
| `mcap`            | Market capitalization                |
| `stablecoins`     | Stablecoin market cap                |
| `fdv`             | Fully diluted valuation              |
| `ofdv`            | Outstanding FDV                      |
| `price`           | Token price                          |

Get current metrics for any protocol or chain.

* `metric`: See [Available Metrics](#available-metrics)
* `name`: Protocol or chain name
* `timeframe`: `24h` (default), `7d`, `30d`, `all` (optional) - used for metrics like fees/volume/revenue

**Returns:** Numeric value

### DEFILLAMA\_HISTORICAL

Get historical data for any metric.

* `metric`: See [Available Metrics](#available-metrics)
* `name`: Protocol or chain name
* `startDate`: Date format `yyyy-mm-dd` or numeric date
* `endDate`: Optional, returns array if provided

**Returns:** Single numeric value or 2-column array (dates, values)

Get all available metrics for a protocol or chain.

* `entity`: Protocol or chain name

**Returns:** 2-column array with metric names and values

### DEFILLAMA\_METRICS

List all available metrics.

## **Returns:** 2-column array with metric names and descriptions

### DEFILLAMA\_CHAINS

List all supported blockchains.

**Returns:** 3-column array with chain name, ticker symbol, and TVL

### DEFILLAMA\_PROTOCOLS

List all tracked protocols.

**Returns:** 5-column array with protocol name, category, symbol, TVL, and market cap

Filter and find yield pools.

**Parameters (all optional):**

* `chain`: Blockchain name (e.g., "Ethereum", "Arbitrum")
* `token`: Token symbol (e.g., "USDC", "ETH")
* `sortBy`: `apy` (default), `tvl`, `apyBase`, `apyReward`
* `limit`: Max results (default: 50)

**Returns:** Array with pool name, chain, project, TVL, APY, tokens

### DEFILLAMA\_YIELD\_POOL

Get detailed information for a specific pool.

* `poolId`: Unique pool identifier

**Returns:** Array with pool details (name, chain, TVL, APY breakdown, tokens, risk metrics)

### DEFILLAMA\_YIELD\_TOP\_POOLS

Get top performing yield pools.

* `limit`: Number of pools (default: 20)

**Returns:** Array with top pools sorted by APY

### DEFILLAMA\_YIELD\_CHAINS

List available chains for yield filtering.

**Returns:** Array of chain names available in yield pools

### DEFILLAMA\_YIELD\_PROJECTS

List available projects for yield filtering.

**Returns:** Array of project names available in yield pools

## Stablecoin Functions

### DEFILLAMA\_STABLECOINS

List all tracked stablecoins.

**Returns:** Array with stablecoin name, symbol, market cap, price, dominant chain

### DEFILLAMA\_STABLECOIN\_MCAP

Get stablecoin market cap.

**Parameters (all optional):**

* `name`: Stablecoin name or symbol (default: "all" for total)
* `chain`: Blockchain filter (default: "all" for aggregate)

**Returns:** Numeric value (market cap in USD)

### DEFILLAMA\_STABLECOIN\_HISTORY

Get historical stablecoin data.

* `name`: Stablecoin name, symbol, or "all"
* `startDate`: Date format `yyyy-mm-dd` or numeric date
* `endDate`: Optional end date (returns array if provided)
* `chain`: Optional blockchain filter (default: "all")

**Returns:** Single value or 2-column array (dates, market caps)

**Examples:**

Example 1 (unknown):
```unknown
DEFILLAMA(metric, name, [timeframe])
```

Example 2 (excel):
```excel
=DEFILLAMA("tvl", "Ethereum")
=DEFILLAMA("fees", "Uniswap-v2", "24h")
=DEFILLAMA("volume", "GMX", "7d")
```

Example 3 (unknown):
```unknown
DEFILLAMA_HISTORICAL(metric, name, startDate, [endDate])
```

Example 4 (excel):
```excel
=DEFILLAMA_HISTORICAL("tvl", "Ethereum", "2024-01-01")
=DEFILLAMA_HISTORICAL("fees", "Uniswap", "2024-01-01", "2024-01-31")
```

---

## Data Definitions

**URL:** llms-txt#data-definitions

**Contents:**
  - Total Value Locked (TVL)
  - Fees
  - Revenue
  - Token Holder Revenue
  - USD Inflows
  - Staked
  - Annual Operational Expenses
  - Total Raised
  - Active Addresses (24h)
  - Treasury

### Total Value Locked (TVL)

For protocols: Value of all coins held in smart contracts of the protocol

For chains: Sum of TVL of the protocols in that chain

In traditional finance terms, TVL is similar to Assets Under Management (AUM). It represents the total value of assets that users deposit into a protocol. This is similar to how a fund or bank might report the total value of client deposits or managed assets.

Total fees paid by users when using the protocol.

Fees are equivalent to what would traditionally be considered Revenue in most off-chain businesses. They reflect the total amount paid by users for using the service, regardless of where those fees end up. This is the top-line number that shows how much the protocol is facilitating in economic activity.

Subset of fees that the protocol collects for itself, usually going to the protocol treasury, the team or distributed among token holders. This doesn't include any fees distributed to Liquidity Providers.

Revenue, in the way we define it here, is closer to Gross Income in traditional accounting. It’s the portion of fees that the protocol keeps for itself after paying out costs to actors like liquidity providers. This is what goes to the team, the treasury, or tokenholders.

### Token Holder Revenue

Subset of revenue that is distributed to tokenholders by means of buyback and burn, burning fees or direct distribution to stakers.

Token Holder Revenue is similar to Dividends in traditional finance terms. It’s the part of protocol revenue that is returned to tokenholders through staking rewards, fee burns, or direct payouts. Like dividends, this shows how much value the protocol is distributing back to its investors.

A protocol's TVL might go down even if more assets are deposited in the scenario where the prices of assets comprising TVL go down, so just looking at the TVL chart is not the best way to see if a protocol is receiving deposits or money is exiting, as that info gets mixed with price movements.

USD Inflows is a metric that fixes that by representing the net asset inflows into a protocol's TVL.

It's calculated by taking the balance difference for each asset between two consecutive days, multiplying that difference by asset price and then summing that for all assets.

If a protocol has all of its TVL in ETH and one day ETH price drops 20% while there are no new deposits or withdrawals, TVL will drop by 20% while USD inflows will be 0$.

Value of governance coins that are staked in the protocol's staking system.

### Annual Operational Expenses

Operational costs for salaries, audits... throughout the year. We collect this data mainly from annual protocol reports on their forums, so it's always referencing old data and likely to be outdated up till 1 year.

Sum of all money raised by the protocol, including VC funding rounds, public sales and ICOs.

### Active Addresses (24h)

Number of unique addresses that have interacted with the protocol directly in the last 24 hours. Interactions are counted as transactions sent directly against the protocol, thus transactions that go through an aggregator or some other middleman contract are not counted here.

The reasoning for this is that this is meant to help measure stickiness/loyalty of users, and users that are interacting with the protocol through another product aren't likely to be sticky.

Value of coins held in ownership by the protocol. By default this excludes coins created by the protocol itself.

In traditional finance, terms, the Treasury is the protocol’s Total Assets. This is what the protocol controls directly, and is often used to fund operations, growth initiatives, or serve as a reserve.

Sum of value in all swaps to or from that token across all Centralized and Decentralized exchanges tracked by coingecko. Example: for SBR this was all the volume done on SBR/ANY pairs on FTX, Serum...

Data for this metric is imported directly from CoinGecko.

Sum of value locked in DEX pools that include that token across all DEXs for which DefiLlama tracks pool data. Example: There's a SOL/SBR pool on Orca (Solana DEX) with 25k of TVL on that pool, so this 25k counts towards the liquidity of SBR.

### Fully Diluted Valuation (FDV)

Fully Diluted Valuation, this is calculated by taking the expected maximum supply of the token and multiplying it by the price. It's mainly used to calculate the hypothetical marketcap of the token if all the tokens were unlocked and circulating.

Data for this metric is imported directly from coingecko.

Volume traded on the DEX, this metric is only applicable to protocols that are DEXs (in this case only Saber), and it's just the sum of value of all trades that went through the DEX on a given day.

This is a manually curated list of events that impacted the protocol. The reason why we display this is just to help the user understand the reason behind changes in the protocol metrics.

Example: When there's a hack that causes a sudden drop in TVL we add an event at that date explaining that a hack was the reason why TVL dropped.

Median APY across DeFi pools tracked by DefiLlama that include a given asset. This is calculated by finding all pools for an asset, then sorting them by APY and finding the median weighted by TVL.

Number of unique github accounts that made at least one commit to a repository in the github organization of a given project.

Number of unique github accounts that made at least one commit on three distinct months to a repository in the github organization of a given project.

### Assets (for CEXs)

This includes all the assets that the CEX has under their custody, excluding any assets that are under a different custodian but are credited inside the CEX for use as collateral.

---

## Frequently Asked Questions

**URL:** llms-txt#frequently-asked-questions

Answers to the most Frequently Asked Questions

#### What is DefiLlama?

DefiLlama is the largest TVL aggregator for DeFi (Decentralized Finance). Our data is fully open-source and maintained by a team of passionate individuals and contributors from hundreds of protocols. Our focus is on accurate data and transparency.

Total Value Locked, or TVL, is the sum of the value of crypto assets that have been deposited by users to a protocol for the purpose of earning rewards or interest.

#### How does DefiLlama get TVL data?

Each project that is listed has an adapter/code that returns its TVL. Preference is given to protocols that make on-chain calls to return the TVL and these make up the majority, but some adapters use subgraphs or APIs. The adapters are all open-source, so they are open for review to everyone.

#### How is DefiLlama funded?

Previously DefiLlama was funded by self-funding, donations and grants. Currently DefiLlama is mainly funded by kickbacks from aggregators used on LlamaSwap and subscriptions.

#### At what frequency is data updated on DefiLlama?

* TVL, Total Borrows, Treasury, Stablecoin Supply, CEX Assets and Oracle TVS update every hour
* For DEX Volume, Fees, Revenues, Earnings and other metrics that aren't based on snapshots like TVL but instead on time ranges: Most protocols are updated hourly, but some protocols only update daily, with updates happening on 0:00 UTC
* Yield data (APY, Borrow APY, Pool TVL...) is updated hourly
* Bridge data is updated hourly

#### Why are the numbers from the API different from the numbers on the webpage?

The webpage feeds off the API, so data from API is updated first and then webpage updates afterwards. Because website pages are cached for performance, you might see different values between both sources, but the delay will be 1 hour at most.

#### What is Pool2 TVL?

Pool2 refers to a type of farm that requires users to take exposure to native tokens issued by the protocol. It is a sort of “secondary pool” to incentivize farmers to continue holding on to the protocol's tokens, or to provide liquidity for these tokens, instead of selling them.

#### What is Staking TVL?

* In many cases, a DeFi protocol will have their core smart contracts with TVL that provides some service, such as a DEX or a lending market, and then separately they'll have a contract where users can stake the protocol's governance token to earn rewards (usually revenue distribution or token inflation). Staking TVL refers to the TVL in these staking contracts, which are independent from the main protocol function.
* Examples are CRV locked into veCRV, AAVE locked into stkAAVE, locked CAKE for veCAKE on PancakeSwap...
* Staking TVL is never used for staking in Chains (eg ETH PoS staking), it's only for DeFi protocols.
* Why we don't include this staking into core TVL by default:\
  \- To avoid penalizing protocols that don't have a token or a staking program.\
  \- Because this staking is independent from the core protocol function and so a large staking TVL doesn't mean that protocol has traction, it muddies TVL as a proxy for traction.\
  \- This staking is largely riskless because if the contracts got hacked the protocol can always cover the loss by minting more governance tokens, and the risk of protocol hack is already baked into the protocol's token. However, for other tokens deposited into the protocol, if the protocol is hacked they would be completely lost. So core TVL provides a signal that the market considers the protocol trustworthy, but staking TVL doesn't provide that signal. Also, staking contracts are independent and simpler than core protocol contracts.

#### What are borrows?

Borrows is a metric found in Lending platforms and refers to the amount of value that has been borrowed through the protocol.

#### What is doublecount?

Doublecount is a toggle found on the DefiLlama website that gives users the option to count or not count tokens such as receipt tokens or LP tokens received from providing liquidity to a protocol and which have since been deposited to another protocol.

#### Why doesn't DefiLlama count ADA/SOL/ETH staked into TVL?

* At DefiLlama we don't count chain staked assets for ANY chain. Users use us to track DeFi adoption, and adding Chain Staking would overshadow the TVL from their DeFi protocols, making chain TVL just a proxy of token marketcap, completely removing usage as a metric to track DeFi adoption. We track liquid staking protocols but these are not included by default into chain TVL.
* Example: As of 2025-03-20, Cardano TVL is 330m$, while 15.84bn$ in ADA are staked. Thus if we included staked ADA into TVL, DeFi would make up only 2% of TVL, and due to the frequent 2-5% daily movements in the price of ADA, users wouldn't be able to tell anything about DeFi from that chart. DeFi adoption could double overnight but if ADA price drops -2.5% the chart would go down.

#### How to list your protocol?

Getting your protocol listed on DefiLlama is very easy and only requires that we have an adapter that returns your projects TVL. We have a guide available on how to write an adapter [here](https://docs.llama.fi/list-your-project/submit-a-project).

#### What is Treasury TVL?

Treasury TVL refers funds in the protocol's treasury, not including the platform's own governance token.

#### Does DefiLlama have an api?

Yes. Our API is an open API and it free to use. Citing DefiLlama as the source is much appreciated. Find the API docs [here](https://defillama.com/docs/api).

#### How can I download DefiLlama data?

DefiLlama data is available to download in CSV format. You can find a “download” .csv button on various areas of the website: protocol page, chains page, overview and the bottom of the side menu bar. The amount of data retrieved depends on where the button is used, using it on the protocol page retrieves data for the specific protocol, using it on the chains page retrieves info by chain, the others retrieve all TVL data on the website.

#### Why don't we include assets in other custodian under a CEX's assets?

* Our users use our CEX asset metrics in order to see how much the market trusts a CEX with their capital, which is used as a proxy for how safe a CEX is to leave their money in. Deposits in a different custodian are completely independent from this and don't provide that safety market signal.
* If we included custodians it'd open the door for our metric to be abused, for example by hypothetical CEX with 100m and 2bn in custodian vaults, displaying their assets as 2.1bn would give the signal that 2.1bn trust them with their money, when actually the opposite is true and 95% of their users trust them so little to keep the custody safe that theyre paying extra to have the custody segregated. If that CEX got hacked or had some issue and 95m was withdrawn, our metrics would show a 4.5% outflow, giving the signal that outflow is minimal and there's no danger of a run on the bank, when 95% have been withdrawn and actually the CEX is on the late stages of a bank run.
* TLDR: by including custodian assets we'd end up giving the opposite signals for our users, and our goal is to provide data that helps in their decisions, not the opposite.

#### Why does DefiLlama rank protocols by premium volume instead of notional volume?

There was a huge problem with washtrading options that had huge notional value but tiny premiums, which led to highly inflated notional volumes. That's why we switched to using premium volume because it reflected usage much better.

---

## What to include as TVL?

**URL:** llms-txt#what-to-include-as-tvl?

**Contents:**
  - TVL
  - TVL Filters
  - Not TVL
  - Edge Cases
  - Unproductive Assets

Total value locked inside a platform / protocol's own contracts by users.

We separate TVL into different types. This lets users decide what they do and do not want to include in the dashboard data. These types are:

* Staking - the platform's own tokens
* Pool2 - staked LP tokens where one side of the market is the platform's own governance token.
* Borrows - deposits borrowed from the platform
* Vesting - Tokens that are not circulating or not issued yet. This mostly applies to vesting protocols where a token with 10M mcap and 1B FDV could have 500M locked, in these cases it makes no sense for TVL from that token to be 500M when mcap of it is only 10M
* Offers - funds that are approved for spending on a non-custodial platform, but not actually deposited into the platform contracts

* Assets that aren't on the blockchain, such as bonds or fiat currency. We don't consider the dollars stored on Tether's bank account as TVL, for example.
* We also don't accept assets that your protocol generates and are locked into other protocols, as that's the later protocols TVL, not your project's. See [this](https://github.com/DefiLlama/DefiLlama-Adapters/pull/60#issuecomment-807045050) for rationale.
* We don't count native token staking. For example, ATOM staking to secure the Cosmos hub isn't counted.

* **Real-World Assets (RWA)**:\
  At present, we only track the tokenization of real-world assets (RWAs), such as bonds, treasuries, and real estate. Only tokenized representations of these assets, issued and traded on the blockchain, are counted towards TVL.

### Unproductive Assets

We are improving the Total Value Locked (TVL) metric by removing unproductive or artificial liquidity. Some assets are deposited only to earn rewards or boost metrics without taking real market risk or providing value to users. These positions often come from a small number of large wallets and do not support actual liquidity for the ecosystem. In some cases, TVL may also be inflated through circular or non-backed assets, making the data misleading. Our goal is to ensure TVL reflects real economic activity and remains transparent for all users.

While we are not placing blame on any team or chain, there may be instances where whales or large liquidity providers attempt to farm incentives without taking meaningful risks. We have also observed cases where unproductive assets are included in TVL through undisclosed arrangements or recycled liquidity. We understand that some projects may have adopted these practices to remain competitive or support growth during early stages. However, these positions can distort the perception of real usage and user participation.

There are common cases to be considered:

* Liquidity pools with a few providers and no trading activities.
* Assets deposited into lending pools with a few lenders and no borrowers.
* Assets deposited into yield/staking pools from a few depositors only to earn points or rewards.
* Wrapper assets that lack verified or provable backing.
* Assets without real user deposits or that can no longer be withdrawn by users.

Our intention is not to call out or discredit any individual protocol. Instead, we want to give all teams and chains the opportunity to align with a more accurate and honest standard. By excluding these unproductive assets, we ensure that TVL remains a reliable and trustworthy metric. This supports meaningful liquidity, real user engagement, and a more representative measurement of value across DeFi.

Our commitment is to provide the community with accurate data, improve transparency, and ensure fair representation for all participants in the ecosystem.

---

## How to write an SDK adapter

**URL:** llms-txt#how-to-write-an-sdk-adapter

**Contents:**
  - Adapters 101
  - Basic adapter
  - Testing

An adapter is just some code that takes in a UNIX timestamp and chain block heights, and returns the balances of assets locked in a protocol, including all the decimals (that is, the way it's stored on chain). Our SDK will convert all raw asset balances into their USD equivalent and sum to obtain total TVL, so you need minimal processing inside the adapter.

Below, you can see the adapter we use for Mint Club on Binance Smart Chain (BSC). Let's walk through it to get a better understanding of how it works.

{% code title="projects/mint-club/index.js" %}

The adapter consists of 3 main sections. First, any dependencies we want to use. Next, an async function containing the code for calculating TVL (where the bulk of the code usually is). Finally, the module exports.

#### Line 4 - Input Parameter:

It is an injected `sdk.ChainApi` object with which you can interact with a given chain through `call/multiCall/batchCall` method based on your need, also stores tvl balances

{% hint style="info" %}
DefiLlama uses a wide variety of sources to price tokens, such as CoinGecko and chain calls to price exotic tokens such as Curve and uniswap LPs. If you find that a token is missing and it's not getting priced in your adapter, just let us know in our discord!
{% endhint %}

#### Line 5 - On Chain Function Calls

Here we use the SDK to get the erc20 token balance of a contract, but this api.call() function can be used to call all sorts of contract functions. Parameters used:

* abi - Because we have used a common erc20 function for Mint Club, we're able to use a string for the 'abi' parameter. However for other contract functions you will need to pass a [JSON ABI (or human-readable abi string)](https://www.quicknode.com/guides/solidity/what-is-an-abi) (can find these on etherscan).
* target - The target address of the contract call.
* params - Optional, must take the same amount of params expected by the on-chain contract function.

#### Line 11 - Adding Data To The Balances Object

In the SDK we have utilities to add data to the balances dictionary. api.add() takes 2 parameters:

1. The token key you want to add to. We will transform the MINT token address so that we can fetch the CoinGecko price.
2. The balance we want to add. (NB: If we were using a CoinGecko ID in position 2, we'd need to divide collateralBalance by 10 \*\* \<MINT token decimals> to convert the raw balance to a real balance).

Note: if you want to add balances of multiple tokens at the same time, you can do so by running `api.addTokens(tokens, balances)`

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/2cbe2f0c40848c3cf3d683dfb62d8a5077939ba4/projects/CthulhuFinance/index.js#L27>" %}
Example add tokens
{% endembed %}

#### Line 23 - Module Exports

The module exports must be constructed correctly, and use the correct keys, so that the DefiLlama UI can show your data. Nest chain TVL (and separate types of TVL like staking, pool2 etc) inside the chain key (eg 'bsc', 'ethereum').

Please also let us know:

* timetravel (bool \[default: true]) - if we can backfill data with your adapter. Most SDK adapters will allow this, but not all. For example, if you fetch a list of live contracts from an API before querying data on-chain, timetravel should be 'false'.
* misrepresentedTokens (bool \[default: false]) - if you have used token substitutions at any point in the adapter this should be 'true'.
* methodology (string) - this is a small description that will explain to DefiLlama users how the adapter works out your protocol's TVL.
* start (number - optional) - the earliest timestamp the adapter will work at.
* hallmarks (array of \[number, string]) - set of events that greatly affected protocol TVL and we display on the chart ([example](https://defillama.com/protocol/uniswap)).

Once you are done writing it you can verify that it returns the correct value by running the following code:

```bash
$ npm install

**Examples:**

Example 1 (javascript):
```javascript
const MINT_TOKEN_CONTRACT = '0x1f3Af095CDa17d63cad238358837321e95FC5915';
const MINT_CLUB_BOND_CONTRACT = '0x8BBac0C7583Cc146244a18863E708bFFbbF19975';

async function tvl(api) {
  const collateralBalance = await api.call({
    abi: 'erc20:balanceOf',
    target: MINT_TOKEN_CONTRACT,
    params: [MINT_CLUB_BOND_CONTRACT],
  });

  api.add(MINT_TOKEN_CONTRACT, collateralBalance)
}

module.exports = {
  methodology: 'counts the number of MINT tokens in the Club Bonding contract.',
  start: 1000235,
  bsc: {
    tvl,
  }
};
```

---
