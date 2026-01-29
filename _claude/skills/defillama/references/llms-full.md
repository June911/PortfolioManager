# DefiLlama and our methodology

We pride ourselves in producing inclusive, non-biased, and community driven statistics for the decentralised finance industry. We do our best to treat all projects equally with regards to what is and isn't included in TVL, how long it takes to list or update a project's TVL, and everything else.

### Our Methodology

At DefiLlama we consider the value of any tokens locked in the contracts of a protocol / platform as TVL. Below are some notes about how our calculations work.

Valuing different tokens:

* Almost all tokens are priced using CoinGecko's API. Where this can't be done, we can accommodate using on-chain methods to quantify the value of a token. This is most commonly done by comparing the pool weights of a very liquid Uniswap V2 market.
* We don't count any tokens that are not circulating or are yet to be issued. For example if a team locks a share of their tokens in a vesting contract we won't count these as TVL, since these tokens haven't been issued yet.
* We don't double-count within the same protocol. If users can deposit a token, get a receipt token and deposit that in another part of your protocol we'll only count it once. For example Cream has an ETH2 liquid staking token, which can be lent on their money market, we only count it once.

Node validators and other chain-native token staking:

* We don't count native token staking. For example, ATOM staking to secure the Cosmos hub isn't counted. Liquid staking protocols are tracked but not counted towards chain TVL by default.

Bridges:

* There are arguments both for including bridge TVL on the origin chain and the destination chain. Therefore we count the TVL of bridge projects but do not contribute them towards the TVL of any chain.

Smart Wallets:

* We don't count funds in smart contract wallets, such as Argent or Gnosis Safe.

In the case of protocols that move money to different chains, TVL is counted on the chain where the users deposited the money and interacted with the protocol.


# How to list a DeFi project

The majority of adapters on DefiLlama are contributed and maintained by their respective communities, with all changes being coordinated through the [DefiLlama/DefiLlama-Adapters](https://github.com/DefiLlama/DefiLlama-Adapters) github repo.

{% hint style="info" %}
Do you want to list a project on our yields or stablecoin dashboard? Check the following guides then:

* [Yields](https://github.com/DefiLlama/yield-server/blob/master/README.md)
* [Stablecoin](https://github.com/DefiLlama/peggedassets-server/blob/master/README.md)
* [Liquidations](https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/liquidations/README.md)
* [Volume and fees dashboards](https://docs.llama.fi/list-your-project/other-dashboards)
  {% endhint %}

If you'd like to list a DeFi project on DefiLlama:

1. Fork the [Adapters repo](https://github.com/DefiLlama/DefiLlama-Adapters) (button towards the top right of the repo page).
2. Add a new folder with the same name as the project to projects/.
3. Write an [SDK adapter](https://docs.llama.fi/list-your-project/how-to-write-an-sdk-adapter) in the new folder.
4. Make a Pull Request with the changes on your fork, to the main DefiLlama Adapters repo, with a brief explanation of what you changed.
5. Wait for someone to either comment on or merge your Pull Request. There is no need to ask for someone to check your PR as they are monitored regularly.
6. Once your PR has been merged, please give 24 hours for the front-end team to load your listing onto the UI.
7. If protocol is already listed and you want to add a new product/version, just make a new adapter and submit a PR. DefiLlama team will make the necessary changes afterwards (adding all protocols under a parent listing).

## How to build an adapter

And adapter is just some code that:

1. Collects data on a protocol by calling some endpoints or making some blockchain calls
2. Computes the TVL of a protocol and returns it

### Next steps

You probably need to write an SDK adapter, for which you could use the following guide:

{% content-ref url="how-to-write-an-sdk-adapter" %}
[how-to-write-an-sdk-adapter](https://docs.llama.fi/list-your-project/how-to-write-an-sdk-adapter)
{% endcontent-ref %}


# How to add a new Blockchain

{% hint style="info" %}
For non-EVM chains just follow the same steps but instead of picking the shortName from chainlist, make one up that adjusts to your chain.
{% endhint %}

#### 1. Fork the [DefiLlama-Adapters](https://github.com/DefiLlama/DefiLlama-Adapters) repo

<https://github.com/DefiLlama/DefiLlama-Adapters>

#### 2. **Add the Blockchain to `chains.json`**

You need to add the name of the blockchain in the `projects/helper/chains.json` file to recognize it as a new supported chain.

**Example Change**:

```json
"chains": [
  "ethereum",
  "binance-smart-chain",
  "polygon",
  "zklink",  // Add your new blockchain here. 
  "fraxtal",
  "zksync"
]
```

You should use the field shortName from <https://chainlist.org/rpcs.json>

***

#### 3. **Add Token Mappings in `tokenMapping.js`**

Add the token mappings for the new blockchain to the [`projects/helper/tokenMapping.js` file](https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/helper/tokenMapping.js#L41). This file maps token addresses to their respective identifiers for accurate tracking and handling.

**Example Change**:

```js
const fixBalancesTokens = {
  zklink: {
    [ADDRESSES.zklink.WETH]: { coingeckoId: "ethereum", decimals: 18 },
  },
  ozone: {
     '0x83048f0bf34feed8ced419455a4320a735a92e9d': { coingeckoId: "ozonechain", decimals: 18 }, 
  },
};
```

This ensures tokens on the new blockchain (`zklink`) are properly recognized, including their `coingeckoId` for price tracking and their decimals.

***

#### 4. Submit a Protocol **using your blockchain (e.g.,** projects/savmswap/index.j&#x73;**)**

Lastly, update the project’s configuration file to add your new blockchain as a valid supported chain. If we don't track any protocol on your blockchain, we can not add it. So make sure to add the new chain under a current project or add a new adapter to track the project on your blockchain

**Example Change**:

```js
const { uniTvlExport } = require('../helper/unknownTokens')

module.exports = uniTvlExport('zklink', '0x1842c9bD09bCba88b58776c7995A9A9bD220A925') //blockchain, factory address
```

5. Submit a Pull Request


# How to write an SDK adapter

### Adapters 101

An adapter is just some code that takes in a UNIX timestamp and chain block heights, and returns the balances of assets locked in a protocol, including all the decimals (that is, the way it's stored on chain). Our SDK will convert all raw asset balances into their USD equivalent and sum to obtain total TVL, so you need minimal processing inside the adapter.

### Basic adapter

Below, you can see the adapter we use for Mint Club on Binance Smart Chain (BSC). Let's walk through it to get a better understanding of how it works.

{% code title="projects/mint-club/index.js" %}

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

{% endcode %}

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

### Testing

Once you are done writing it you can verify that it returns the correct value by running the following code:

```bash
$ npm install
# if you want debug logs
$ export LLAMA_DEBUG_MODE="true" 
# Replace with your adapter's name
$ node test.js projects/mint-club/index.js 
```

If the adapter runs successfully, the console will show you a breakdown of your project's TVL in USD. If it all looks accurate, you're ready to submit.

### Submit 🎉

Just submit a PR to [the adapter repository on Github](https://github.com/DefiLlama/DefiLlama-Adapters)!


# Functions we've written so you don't have to

### Exports Helpers

Exporting empty TVL - if your project has filtered TVL only, here's an easy way to export core TVL as empty.

```
module.exports = {
    bsc: {
        tvl: () => ({}),
        staking
    }
};
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/arcx.js>" %}
Example adapter
{% endembed %}

### Token balance queries

if you have a known set of tokens and contract addresses, there are few ways to fetch and export it as tvl using `sumTokensExport`

if single contract and multiple tokens

```
const { sumTokensExport } = require("./helper/unwrapLPs");

module.exports = {
    fantom: {
        tvl: sumTokensExport({ 
          owner: '0x..., 
          tokens: [ '0x...',...   ],
        }),
    }
};
```

if there are multiple contracts to look up:

```
const { sumTokensExport } = require("./helper/unwrapLPs");

module.exports = {
    fantom: {
        tvl: sumTokensExport({ 
          owners: ['0x...', '0x...', ...],
          tokens: [ '0x...',...   ],
        }),
    }
};
```

if all contracts dont share same set of tokens:

```
const { sumTokensExport } = require("./helper/unwrapLPs");

module.exports = {
    fantom: {
        tvl: sumTokensExport({ 
          tokensAndOwners: [
            // [tokenAddress, ownerContractAddress]
            ['0x...', '0x...'],
            ['0x...', '0x...'],
          ],
        }),
    }
};
```

if any of these tokens are LP tokens, set `resolveLP: true` to resolve them into underlying tokens

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/velaro/index.js>" %}
Example adapter
{% endembed %}

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/aevo/index.js>" %}
Example adapter
{% endembed %}

### Solana Helpers

getTokenBalance is used for getting a solana account's balance of a particular token.

```
const { getTokenBalance } = require("../helper/solana");
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/solend/index.js>" %}
Example Solana Adapter
{% endembed %}

### Transforming Tokens That Aren't On CoinGecko

{% hint style="info" %}
DefiLlama uses a wide variety of sources to price tokens, such as CoinGecko and chain calls to price exotic tokens such as Curve and uniswap LPs. If you find that a token is missing and it's not getting priced in your adapter, just let us know in our discord!
{% endhint %}

To count the TVL of LP token balances, the positions must be unwrapped into their underlying tokens.

```
const { sumTokens2 } = require('../helper/unwrapLPs');

const balances = {};
...
return sumTokens2({ balances, tokensAndOwners: [...], api, resolveLP: true })
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/drachma/index.js>" %}
Example Unwrap Uni V2 Adapter
{% endembed %}

### Getting Block Heights

For lesser known EVM chains sometimes the block height wont be available in the third parameter passed to the adapter's TVL function. In this case you can use getBlock to fetch the block height.

```
const { getBlock } = require('../helper/http');
block = await getBlock(timestamp, chain, chainBlocks);
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/atlendis/index.js>" %}
Example Get Block Adapter
{% endembed %}


# Staking and Pool2

The stakings and pool2 functions make it really simple to add any native token TVL.

```
const { stakings } = require("../helper/staking");
const { pool2s } = require("../helper/pool2");
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/bitpif/index.js>" %}
Example Stakings Adapter
{% endembed %}

If your protocol token isn't on GitHub, you can estimate the USD value of the token using stakingPriceLP. This function will use uniV2 pool weights we determine the value of the staked tokens. (NB: there must be a Uni V2 pool with your coin in, which has significant liquidity. Otherwise the price oracle will be unreliable and vulnerable to manipulation.)

```
const { stakingPricedLP } = require("../helper/staking");
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/corgiswap.js>" %}
Example Price From LP Adapter
{% endembed %}


# Fork helpers

### Uniswap V2

There are a few different helpers for Uni V2 forks but we recommend using `uniTvlExport`.

```javascript
const { uniTvlExport } = require('../helper/unknownTokens')
const chain = 'yourChain'
const factory = '0x...' // v2 factory address

module.exports = uniTvlExport(chain, factory)
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/kekswap/index.js>" %}
Example Uni V2 Adapter
{% endembed %}

### Uniswap V3

There are a few different helpers for Uni V3 forks but we recommend using `uniTvlExport`.

```javascript
const { uniV3Export } = require('../helper/uniswapV3')

module.exports = uniV3Export({
  chainX: { factory: '0x...', fromBlock: 'block when factory contract was deployed' },
  chainY: { factory: '0x...', fromBlock: 'block when factory contract was deployed' },
})
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/beamswap-v3/index.js>" %}
Example Uni V3 Adapter
{% endembed %}

### GMX

```javascript
const { gmxExports } = require('../helper/gmx')

module.exports = {
  bsc: {
    tvl: gmxExports({ vault: '0x...', })
  }
}
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/nex/index.js>" %}
Example GMX Adapter
{% endembed %}

### Aave

```javascript
const { aaveExports } = require("../helper/aave")
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/klap/index.js>" %}
Example Aave Fork Adapter
{% endembed %}

### Compound

```javascript
const { compoundExports2 } = require("../helper/compound");
module.exports = {
  polygon: compoundExports2({ 
    comptroller: '0x...',
    cether: '0x...', // optional, needed if gas token is used
  }),
};
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/basilisk/index.js>" %}
Example Compound Fork Adapter
{% endembed %}

### Liquity

```javascript
const { getLiquityTvl } = require("../helper/liquity.js")

module.exports = {
  chainX: {
    tvl: getLiquityTvl('0x...'),
  }
}
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/liquidloans-io/index.js>" %}
Example Liquity Fork Adapter
{% endembed %}

### Balancer V2

```javascript

const { onChainTvl } = require('../helper/balancer')

module.exports = {
  metis: {
    tvl: onChainTvl('0x...', <startBlock>),
  }
}
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/hummus-weighted/index.js>" %}
Example Balancer V2 Fork Adapter
{% endembed %}


# General EVM contract calls

### Balance Calls

use `sumTokens2` method from helper to return token balances

For example, you have a vault with USDC and ETH tokens in it in arbitrum

```javascript


const { sumTokensExport, sumTokens } = require('./helper/unwrapLPs')

const owner = '0x...' // vault address
const tokens = [
  '0xff970a61a04b1ca14834a43f5de4533ebddb5cc8', // USDC
  '0x0000000000000000000000000000000000000000', // ETH
]

module.exports = {
  arbitrum: {
    tvl: sumTokensExport({ owner, tokens })
  }
}

// or 

module.exports = {
  arbitrum: {
    tvl: async (api) => {
      return sumTokens2({ owner, tokens, api, })
    }
  }
}
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/twindex/index.js>" %}
Example ERC20 Token Balance Adapter
{% endembed %}

### Custom Contract Calls

Contract calls are the most common ways of recording TVL.

```javascript
const response = await api.call({<params>})
```

Often after a single contract call you'll also want to add the balance to your balances object, which can be easily done with sumSingleBalance.

```
await sdk.util.sumSingleBalance(balances, tokenAddress, balanceOfToken);
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/manarium/index.js>" %}

When you have lots of calls to functions with the same ABI, it's easier to use multiCall and sumMultiBalanceOf.

```javascript
const tokensInacBTC = [
  '0x2260fac5e5542a773aa44fbcfedf7c193bc2c599',
  '0xEB4C2781e4ebA804CE9a9803C67d0893436bB27D'
];

const acBTCTokenHolder = '0x73FddFb941c11d16C827169Bb94aCC227841C396';

const underlyingacBTC = await api.multiCall({
  calls: tokensInacBTC.map(token => ({
    target: token,
    params: [acBTCTokenHolder]
  })),
  abi: 'erc20:balanceOf',
  withMetadata: true,
});

sdk.util.sumMultiBalanceOf(balances, underlyingacBTC);
```

{% embed url="<https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/acoconut/index.js>" %}
Example MultiCall Adapter
{% endembed %}


# What to include as TVL?

### TVL

Total value locked inside a platform / protocol's own contracts by users.

### TVL Filters

We separate TVL into different types. This lets users decide what they do and do not want to include in the dashboard data. These types are:

* Staking - the platform's own tokens
* Pool2 - staked LP tokens where one side of the market is the platform's own governance token.
* Borrows - deposits borrowed from the platform
* Vesting - Tokens that are not circulating or not issued yet. This mostly applies to vesting protocols where a token with 10M mcap and 1B FDV could have 500M locked, in these cases it makes no sense for TVL from that token to be 500M when mcap of it is only 10M
* Offers - funds that are approved for spending on a non-custodial platform, but not actually deposited into the platform contracts

### Not TVL

* Assets that aren't on the blockchain, such as bonds or fiat currency. We don't consider the dollars stored on Tether's bank account as TVL, for example.
* We also don't accept assets that your protocol generates and are locked into other protocols, as that's the later protocols TVL, not your project's. See [this](https://github.com/DefiLlama/DefiLlama-Adapters/pull/60#issuecomment-807045050) for rationale.
* We don't count native token staking. For example, ATOM staking to secure the Cosmos hub isn't counted.

### Edge Cases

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


# How to update a project

### Update TVL

If you'd like to update the code used to calculate the TVL of a DeFi project already listed on DefiLlama:

1. Fork the [Adapters repo](https://github.com/DefiLlama/DefiLlama-Adapters) (button towards the top right of the repo page).
2. Make your changes to the fork (generally easiest by cloning your new fork into a desktop IDE).
3. Make a Pull Request from your fork, to the main DefiLlama Adapters repo, with a brief explanation of what you changed.
4. Wait for someone to either comment on or merge your Pull Request. There is no need to ask for someone to check your PR as they are monitored regularly.

### Events

If you'd like to update or add an **Event** to a DeFi project listed on DefiLlama:

1. Same as steps 1 & 2 above, fork the [Adapters repo](https://github.com/DefiLlama/DefiLlama-Adapters) (button towards the top right of the repo page) so that you can make your changes.
2. Add a "hallmarks" export to module.exports and add your hallmark as an array inside of an array (i.e. hallmarks: \[\["2025-05-29", "what happened"]]. You can add more by separating the inner arrays with a comma(","). View an example of hallmark entries [here](https://github.com/DefiLlama/DefiLlama-Adapters/blob/main/projects/uniswap/index.js#L57). The dates must follow the YYYY-MM-DD standard.
3. Once you have added the Hallmarks make a Pull Request from your fork, to the main DefiLlama Adapters repo, with a brief explanation of what you changed.
4. Hallmarks is not for adding any product development but instead its meant to explain changes in TVL. Only add events that had an impact on the TVL of a project.
5. Wait for someone to either comment on or merge your Pull Request. There is no need to ask for someone to check your PR.

### Update metadata (name, description...)

If you'd like to update the metadata (name, description, adding an audit, etc) of a project already listed on DefiLlama:

1. This information can be updated from the [data.ts](https://github.com/DefiLlama/defillama-server/blob/master/defi/src/protocols/data.ts), [data2.ts](https://github.com/DefiLlama/defillama-server/blob/master/defi/src/protocols/data2.ts), data3.ts and data4.ts files.
2. Fork the [defillama-server repo](https://github.com/DefiLlama/defillama-server) (button towards the top right of the repo page).
3. Find your protocol and make your changes to the fork (generally easiest by cloning your new fork into a desktop IDE).
4. Make a Pull Request from your fork, to the main defiLlama-server repo, with a brief explanation of what you changed.
5. Wait for someone to either comment on or merge your Pull Request.

### Update logo

To update the logo:

1. Fork the [icons repo](https://github.com/DefiLlama/icons) (button towards the top right of the repo page).
2. Add your icon to the public [icons](https://github.com/DefiLlama/defillama-app/tree/main/public/icons) file as a 240px x 240px .jpg \*\*Please save the file under the very same name as the protocol.
3. Make a Pull Request from your fork
4. Wait for someone to either comment on or merge your Pull Request.


# How to write dimensions adapters

This guide will help you create adapters for DefiLlama's various dashboards, including [fees](https://defillama.com/fees), [volumes](https://defillama.com/dexs), [aggregators](https://defillama.com/aggregators), [derivatives](https://defillama.com/derivatives), [Bridge Aggregators](https://defillama.com/bridge-aggregators), [Options](https://defillama.com/options), and others.

## What is an Adapter?

An adapter is some code that:

1. Collects data on a protocol by calling some endpoints or making blockchain calls
2. Computes a response and returns it

It's a TypeScript file that exports an async function which takes a FetchOptions object containing:

* startTimestamp: Unix timestamp for start of period
* endTimestamp: Unix timestamp for end of period
* startBlock: Block number corresponding to start timestamp
* endBlock: Block number corresponding to end timestamp
* createBalances: Helper function to track token balances
* api: Helper for making contract calls
* getLogs: Helper for fetching event logs

The function returns an object with metrics (like fees, volume, etc.) for that time range.

## Introduction to Dimension Adapters

DefiLlama's dashboards track various metrics (dimensions) for DeFi protocols. Each dashboard focuses on specific dimensions:

* **Dexs dashboard**: Tracks trading volume from DEXs (spot/swaps)
* **Fees dashboard**: Tracks fees and revenue from all types of protocols
* **Aggregators dashboard**: Tracks volume from DEX aggregators
* **Derivatives dashboard**: Tracks volume from derivatives protocols
* **Aggregator-Derivatives dashboard**: Tracks volume from aggregator-derivatives protocols
* **Bridge Aggregators dashboard**: Tracks volume from bridge aggregators
* **Options dashboard**: Tracks notional and premium volume from options DEXs

## How to List Your Project

The majority of adapters for DefiLlama dashboards are contributed and maintained by their respective communities, with all changes being coordinated through the [`DefiLlama/dimension-adapters` GitHub repo](https://github.com/DefiLlama/dimension-adapters).

To add your protocol to any dashboard, follow these steps:

1. Fork the [`dimension-adapters`](https://github.com/DefiLlama/dimension-adapters) repository
2. Create a new file at `[dashboard]/yourProtocolName/index.ts` or `[dashboard]/yourProtocolName.ts` (where `[dashboard]` is the relevant folder like `fees`, `dexs`, `aggregators`, `aggregator-derivatives`, `bridge-aggregators`, `options`, etc.)
3. Implement your adapter following the guidelines in this document
4. Test your adapter using `npm test [dashboard] yourProtocolName`
5. Submit a PR! A llama will review it and merge it. Once merged, it can take up to 24h to be available in the dashboard

{% hint style="info" %}
Seeing issues getting logs or with calls at historical blocks? You can replace the RPC being used by creating a .env file and filling it with rows like this: ETHEREUM\_RPC="https\://..." BSC\_RPC="https\://..." POLYGON\_RPC="https\://..." ...
{% endhint %}

## Basic Example

Let's start with a simple, complete example of a fees adapter:

```typescript
import { FetchOptions, SimpleAdapter } from "../../adapters/types";
import { CHAIN } from "../../helpers/chains";

const FeeCollectedEvent = "event FeesCollected(address indexed _token, address indexed _integrator, uint256 _integratorFee, uint256 _lifiFee)"

const LIFIFeeCollector = '0xbD6C7B0d2f68c2b7805d88388319cfB6EcB50eA9';

const fetch = async (options: FetchOptions) => {
  const dailyFees = options.createBalances();
  const data: any[] = await options.getLogs({
    target: LIFIFeeCollector,
    eventAbi: FeeCollectedEvent,
  });
  data.forEach((log: any) => {
    dailyFees.add(log._token, log._integratorFee);
  });
  return { dailyFees, dailyRevenue: dailyFees, dailyProtocolRevenue: dailyFees };
};

const methodology = {
  Fees: 'All fees paid by users for swap and bridge tokens via LI.FI.',
  Revenue: 'Fees are distributed to LI.FI.',
  ProtocolRevenue: 'Fees are distributed to LI.FI.',
}

const adapter: SimpleAdapter = {
  version: 2,
  fetch,
  chains: [CHAIN.ETHEREUM],
  start: '2023-07-27',
  methodology
}

export default adapter;
```

### Adapter Structure

The object exported by your adapter file defines its behavior. The main configuration object holds a `version` key and supports two different structures:

**Recommended Structure**: For protocols with the same fetch logic across all chains, you can use the simplified structure with `fetch`, `chains`, `start`, and `methodology` at the root level.

### SimpleAdapter Properties

* **fetch**: The core async function that returns different dimensions of a protocol. The dimensions returned depend on which dashboard you're targeting (e.g., `dailyVolume` for the dexs dashboard, `dailyFees` for the fees dashboard). See "Core Dimensions" below.
* **chains**: Array of chain constants (e.g., `[CHAIN.ETHEREUM, CHAIN.POLYGON]`) indicating which chains this adapter supports.
* **start**: The earliest timestamp (as YYYY-MM-DD or unix timestamp) we can pass to the fetch function. This tells our servers how far back we can get historical data.
* **methodology**: (Optional) Object describing how different dimensions are calculated. See "Metadata and Methodology" below.
* **runAtCurrTime**: (Optional, defaults to `false`) Boolean flag. Set to `true` if the adapter can only return the latest data (e.g., last 24h) and cannot reliably use the `startTimestamp` and `endTimestamp` passed to `fetch`.

#### Example of Multi-chain Root-level Structure

```typescript
import { CHAIN } from "../../helpers/chains";

const methodology = {
  Fees: 'All fees paid by users for protocol operations.',
  Revenue: 'Fees distributed to the protocol.',
  ProtocolRevenue: 'Fees distributed to the protocol treasury.',
}

const adapter: SimpleAdapter = {
  version: 2,
  fetch,
  chains: [CHAIN.ETHEREUM, CHAIN.POLYGON, CHAIN.ARBITRUM],
  start: '2023-01-01',
  methodology
}
```

## Testing Your Adapter

Test your adapter locally before submitting a PR:

```
> npm test [dashboard] [protocolSlug]
> npm test [dashboard] [protocolSlug] [timestamp]
```

```
npm test fees katana
```

To test at specific day (unix format or yyyy-mm-dd):

```
npm test fees katana 1662110960
npm test dexs katana 2025-04-10
```

This checks if your adapter correctly returns data for the requested time period.

### Adapter Version

The top-level `version` key specifies the adapter version:

* **Version 2 (Recommended)**: `version: 2`. These adapters accept arbitrary start and end timestamps as input to `fetch`, allowing for flexible time ranges.
* **Version 1**: `version: 1`. Use this only if your `fetch` function can run for fixed time periods only (00:00 to 23:59 of a given day), typically because the underlying data source only provides daily data.

### Core Dimensions

Your `fetch` function should return an object containing properties corresponding to the metrics (dimensions) relevant to the dashboard you are targeting. All dimensions should be returned as balance objects (`Object<string>`) where keys are the token identifiers (e.g., `ethereum:0x...`) and values are the raw amounts (no decimal adjustments).

> **Minimum Requirements:** To be listed, your adapter **must** provide accurate `dailyFees` and `dailyRevenue` dimensions. Other daily dimensions like `dailyHoldersRevenue` are highly encouraged for better insights but are secondary. Cumulative `total*` dimensions are deprecated and should not be used.

Here are the standard dimensions grouped by dashboard type:

**Dexs and Dex Aggregators Dimensions:**

* `dailyVolume`: (**Required**) Trading volume for the period.

**Derivatives and Aggregators-Derivatives Dimensions:**

* `dailyVolume`: (**Required**) Perpetual trading volume for the period.
* `openInterestAtEnd`: (Optional) Open interest at the end of the period.
* `longOpenInterestAtEnd`: (Optional) Long open interest at the end of the period.
* `shortOpenInterestAtEnd`: (Optional) Short open interest at the end of the period.

**Bridge Aggregators Dimensions:**

* `dailyBridgeVolume`: (**Required**) Bridge volume for the period.

**Options Dimensions:**

* `dailyNotionalVolume`: (**Required**) Notional volume of options contracts traded/settled.
* `dailyPremiumVolume`: (**Required**) Premium volume collected/paid.
* `openInterestAtEnd`: (Optional) Open interest at the end of the period.
* `longOpenInterestAtEnd`: (Optional) Long open interest at the end of the period.
* `shortOpenInterestAtEnd`: (Optional) Short open interest at the end of the period.

**Fees Dimensions:**

* `dailyFees`: (**Required**) All fees and value collected from *all* sources (users, LPs, yield generation, liquid staking rewards, etc.), excluding direct transaction/gas costs paid by users to the network. This represents the total value flow into the protocol's ecosystem due to its operation.
* `dailyUserFees`: (Optional, but helpful) The portion of `dailyFees` directly paid by end-users (e.g., swap fees, borrow interest, liquidation penalties, marketplace commissions paid by buyers/sellers).
* `dailyRevenue`: (**Required**) The portion of `dailyFees` kept by the protocol entity itself, distributed either to the treasury (`dailyProtocolRevenue`) or governance token holders (`dailyHoldersRevenue`).
  * `dailyRevenue = dailyProtocolRevenue + dailyHoldersRevenue`
* `dailyProtocolRevenue`: (Optional, clarifies revenue split) The portion of `dailyRevenue` allocated to the protocol's treasury or core team.
* `dailyHoldersRevenue`: (Optional, but important for protocols distributing to holders) The portion of `dailyRevenue` distributed to governance token holders (e.g., via staking rewards, buybacks, burns).
* `dailySupplySideRevenue`: (Optional, but helpful) The portion of `dailyFees` distributed to liquidity providers, lenders, or other suppliers of capital/resources essential to the protocol's function.
* `dailyBribeRevenue`: (Optional, specific use case) Governance token paid as bribe/incentive for token holder action.
* `dailyTokenTax`: (Optional, specific use case) Fees generated from a tax applied to token transfers.

**Fee/Revenue Attribution Examples by Protocol Type:**

If you are unsure how to classify fees and revenues, refer to this table or contact us at <support@defillama.com> or ask on Discord:

<figure><img src="https://2397802182-files.gitbook.io/~/files/v0/b/gitbook-x-prod.appspot.com/o/spaces%2F-MVnGnXr5_eAilN_e5PP%2Fuploads%2Fgit-blob-6a74c9bfc5226afb0906fbc2f5ccbeb5dd3d8a60%2Fimage.png?alt=media" alt=""><figcaption></figcaption></figure>

| Attribute         | DEXs                                        | Lending                                    | Chains                                         | NFT Marketplace                        | Derivatives                      | CDP                        | Liquid Staking                  | Yield                              | Synthetics                       |
| ----------------- | ------------------------------------------- | ------------------------------------------ | ---------------------------------------------- | -------------------------------------- | -------------------------------- | -------------------------- | ------------------------------- | ---------------------------------- | -------------------------------- |
| UserFees          | Swap fees paid by users                     | Interest paid by borrowers                 | Gas fees paid by users                         | Fees paid by users                     | Fees paid by users               | Interest paid by borrowers | % of rewards paid to protocol   | Paid management + performance fees | Fees paid by users               |
| Fees              | =UserFees                                   | =UserFees                                  | =UserFees                                      | =UserFees                              | UserFees + burn/mint fees        | =UserFees                  | Staking rewards                 | Yield                              | =UserFees                        |
| Revenue           | % of swap fees going to protocol governance | % of interest going to protocol governance | Burned coins (fees-sequencerCosts for rollups) | Marketplace revenue + creator earnings | Protocol governance revenue      | =ProtocolRevenue           | =ProtocolRevenue                | =ProtocolRevenue                   | =ProtocolRevenue                 |
| ProtocolRevenue   | % of swap fees going to treasury            | % of interest going to protocol            | \*                                             | Marketplace revenue                    | Value going to treasury          | Interest going to treasury | =UserFees                       | =UserFees                          | % of fees going to treasury      |
| HoldersRevenue    | Money going to gov token holders            | \*                                         | \*                                             | \*                                     | Value going to gov token holders | \*                         | \*                              | \*                                 | % of fees going to token holders |
| SupplySideRevenue | LPs revenue                                 | Interest paid to lenders                   | \*                                             | \*                                     | LP revenue                       | \*                         | Revenue earned by stETH holders | Yield excluding protocol fees      | LPs revenue                      |

> **Notes:**
>
> * Protocol governance includes treasury + gov token holders.
> * `Revenue = HoldersRevenue + ProtocolRevenue`.
> * Asterisk (\*) indicates typically not applicable or zero for that category.

## Implementation Steps

Building the `fetch` function is the core task. Here's a breakdown:

1. **Identify Supported Chains**: Determine which blockchains your protocol runs on by referencing the [chains.ts](https://github.com/DefiLlama/dimension-adapters/blob/master/helpers/chains.ts) file. For the recommended root-level structure, add these to the `chains` array. For chain-specific configurations, you'll need a `BaseAdapter` entry for each chain.
2. **Define Start Dates**: Find your protocol's deployment date to set the `start` property (root-level for consistent dates, or per-chain for different deployment dates). This enables proper data backfilling.
3. **Choose Data Source(s)**: Select the appropriate method(s) to retrieve the necessary data for calculating dimensions. Common approaches are detailed below.

## Data Source Examples

Choose the appropriate data source based on your protocol's architecture. The `fetch` function receives an `options` object containing helper utilities like `createBalances`, `getLogs`, `api` (for contract calls), `queryDuneSql`, etc.

### On-Chain Event Logs

Ideal for tracking specific events that generate fees or volume:

```typescript
const fetch = async ({ getLogs, createBalances }) => {
  const dailyFees = createBalances();
  const dailyRevenue = createBalances();
  
  const logs = await getLogs({
    target: "0xcf205808ed36593aa40a44f10c7f7c2f67d4a4d4",
    eventAbi: 'event Trade(address trader, address subject, bool isBuy, uint256 shareAmount, uint256 ethAmount, uint256 protocolEthAmount, uint256 subjectEthAmount, uint256 supply)'
  });
  
  logs.forEach(log => {
    dailyFees.addGasToken(log.protocolEthAmount * 2);  // Example: Total fees
    dailyRevenue.addGasToken(log.protocolEthAmount);   // Example: Protocol's share
  });
  
  return { dailyFees, dailyRevenue };
};
```

Example: [Ostium](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/ostium/index.ts)

### Token Transfer Tracking

Track tokens received by protocol treasury/fee addresses:

```typescript
import { addTokensReceived } from '../../helpers/token';

const fetch = async (options: FetchOptions) => {
  // Track ERC20 token transfers to treasury
  const dailyFees = await addTokensReceived({
    options,
    tokens: ["0x4200000000000000000000000000000000000006"], // WETH on Base
    targets: ["0xbcb4a982d3c2786e69a0fdc0f0c4f2db1a04e875"] // Treasury
  });

  // Example: Assuming all received tokens are fees and revenue
  return { dailyFees, dailyRevenue: dailyFees }
}
```

Example: [Synthetix](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/synthetix.ts)

### Subgraphs

Fast queries for protocols with well-maintained subgraphs:

```typescript
import { request } from "graphql-request";

const fetch = async (options: FetchOptions) => {
  const dailyVolume = options.createBalances();
  
  const query = `{
    volumeStats(where: {timestamp_gte: ${options.startTimestamp}, timestamp_lt: ${options.endTimestamp}}) {
      volumeUSD
      token
    }
  }`;
  
  const { volumeStats } = await request("https://api.thegraph.com/subgraphs/name/protocol/subgraph", query);
  
  volumeStats.forEach(stat => {
    // Assuming volumeUSD needs conversion if not directly usable
    dailyVolume.add(stat.token, stat.volumeUSD); 
  });
  
  return { dailyVolume };
};
```

Examples:

* [Curve](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/curve.ts)
* [LlamaLend](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/llamalend.ts)
* [TheGraph](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/thegraph.ts)
* [Dackieswap](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/dackieswap.ts)

### Query Engines (Dune, Flipside, Allium)

For complex queries or when direct blockchain access is too expensive:

```typescript
const fetch = async (options: FetchOptions) => {
  const dailyFees = options.createBalances();
  
  const results = await options.queryDuneSql(`
    SELECT 
      SUM(amount) as fees,
      token_address
    FROM ethereum.transactions
    WHERE to_address = '0x123...abc' -- Example fee address
      AND block_time >= FROM_UNIXTIME(${options.startTimestamp})
      AND block_time < FROM_UNIXTIME(${options.endTimestamp})
    GROUP BY token_address
  `);
  
  if (results && results.length > 0) {
    results.forEach(row => {
      dailyFees.add(row.token_address, row.fees);
    });
  }
  
  return { dailyFees };
};
```

Example: [Pumpswap](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/pump-swap/index.ts)

### Contract Calls

For protocols where data is accessible through view functions or requires multiple contract interactions:

```typescript
const fetch = async (options: FetchOptions) => {
  const dailyFees = options.createBalances();
  
  // Example: Get plugin data through contract calls
  const plugins = await options.api.call({
    target: "0xd7ea36ECA1cA3E73bC262A6D05DB01E60AE4AD47", // Contract address
    abi: "address[]:getPlugins",
  });
  
  // Use multiCall for efficiency when making multiple similar calls
  const bribes = await options.api.multiCall({
    abi: "function getBribe() returns (address)",
    calls: plugins
  });
  
  // Example: Collect fee data from events emitted by bribe contracts
  for (const bribe of bribes) {
    const logs = await options.getLogs({
      target: bribe,
      eventAbi: "event Bribe__RewardNotified(address indexed rewardToken, uint256 reward)",
    });
    
    logs.forEach((log) => {
      dailyFees.add(log.rewardToken, log.reward);
    });
  }
  
  return { dailyFees };
};
```

Example: [Beradrome](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/beradrome/index.ts)

## Metadata and Methodology

Always include a `methodology` object to explain how your metrics are calculated. This is crucial for transparency.

```typescript
const methodology = {
  Fees: "Describes how total fees are calculated (e.g., Users pay 0.3% on each swap).",
  Revenue: "Describes how protocol revenue is calculated (e.g., Protocol keeps 0.05% of each swap).",
  SupplySideRevenue: "Describes how revenue distributed to LPs/suppliers is calculated (e.g., LPs receive 0.25% of each swap)."
  // Add methodology for other dimensions like Volume, PremiumVolume etc. as applicable
}

const adapter: SimpleAdapter = {
  version: 2,
  fetch,
  chains: [CHAIN.ETHEREUM],
  start: '2023-01-01',
  methodology
}
```

## Breakdown Labels & Income Statement

Our adapter allows to break data into multiple sub-parts, you may want to use breakdown labels when:

* Adapter has multiple sources of fees
* Adapter has multiple destinations to distribute fees

#### Add breakdown labels

```js
// instead add all fees into dailyFees
dailyFees.add('0x0000000000000000000000000000000000000000', 1e18)

// you can break fees into subparts - for Lido
dailyFees.add('0x0000000000000000000000000000000000000000', 5e17, 'Staking Rewards')
dailyFees.add('0x0000000000000000000000000000000000000000', 5e17, 'MEV Rewards')

// you can break fees into subparts - for Aave
dailyFees.add('0x0000000000000000000000000000000000000000', 6e17, 'Borrow Interest')
dailyFees.add('0x0000000000000000000000000000000000000000', 2e17, 'GHO Borrow Interest')
dailyFees.add('0x0000000000000000000000000000000000000000', 2e17, 'Liquidation Fees')

// you can break fees into subparts - for Euler
dailyFees.add('0x0000000000000000000000000000000000000000', 6e17, 'Borrow Interest')
dailyFees.add('0x0000000000000000000000000000000000000000', 2e17, 'Protocol Fees')
dailyFees.add('0x0000000000000000000000000000000000000000', 2e17, 'Curators Fees')
```

Because label is a string, you can put anything into it, please check our redefine labels and use them except your adapter has specific labels. <https://github.com/DefiLlama/dimension-adapters/blob/master/helpers/metrics.ts>

#### Describe your labels

If you add labels to adapter, always include a `breakdownMethodology` object to explain how your labels are calculated.

```js
const breakdownMethodology = {
  Fees: {
      "Staking Rewards": "ETH validators rewards.",
      "MEV Rewards": "MEV rewards from ETH execution layer.",
  },
  Revenue: "Lido takes 10% all validators and NEV rewards.",
}

const adapter: SimpleAdapter = {
  version: 2,
  fetch,
  chains: [CHAIN.ETHEREUM],
  start: '2023-01-01',
  methodology, // explain common metrics
  breakdownMethodology, // explain breakdown labels
}
```

Example: [Lido](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/lido.ts)

## Important Considerations

### Precision

Use the `BigNumber` library (available via `options.createBalances()` or direct import) for mathematical operations involving token amounts, especially when dealing with different decimals or potentially large/small numbers, to avoid JavaScript precision issues.

```typescript
import BigNumber from "bignumber.js";

// ... inside fetch function
const feesInGas = new BigNumber(graphRes["fees"]);
const ethGasPrice = await getGasPrice(timestamp); // Assuming getGasPrice helper exists
const dailyFees = options.createBalances(); // Create a Balances object

dailyFees.addGasToken(feesInGas.multipliedBy(ethGasPrice).toString()); 

return {
  dailyFees,
  dailyRevenue: dailyFees
}; 
```

## Helper Functions Reference

DeFiLlama provides numerous helper functions to simplify common tasks in adapter development. These are available either via direct import or through the `options` object passed to your `fetch` function.

### Protocol-Specific Helpers (Common Abstractions)

These helpers provide high-level abstractions for common DeFi protocol archetypes.

#### Uniswap V2/V3-like Protocols

* **`uniV2Exports` / `getUniV2LogAdapter`**: Generates adapter configurations for Uniswap V2-style DEXes across multiple chains.

  ```typescript
  import { uniV2Exports } from '../helpers/uniswap';

  // Example for a Uniswap V2 fork on BSC
  export default uniV2Exports({
    [CHAIN.BSC]: {
      factories: ['0x123...abc'], // Factory address
      fees: {
        type: 'fixed', // Or 'variable' or 'stable'
        feesPercentage: 0.3 // Swap fee percentage
      }
    }
    // Other chains...
  });
  ```

  Examples:

  * [Nile Exchange V1](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/nile-exchange-v1/index.ts) (V2-style)
  * [Hydrometer](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/hydrometer/index.ts)
  * [ABCDEFX](https://github.com/DefiLlama/dimension-adapters/blob/master/dexs/abcdefx/index.ts)
* **`uniV3Exports`**: Creates adapters for Uniswap V3-style DEXes, supporting variable fees and multiple pools.

  ```typescript
  import { uniV3Exports } from '../helpers/uniswap';

  // Example for a Uniswap V3 fork on Scroll
  export default uniV3Exports({
    [CHAIN.SCROLL]: { 
      factory: '0xAAA32926fcE6bE95ea2c51cB4Fcb60836D320C42',
      // Optional custom fee handling or additional configurations
    }
    // Other chains...
  })
  ```

  Example:

  * [2thick](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/2thick.ts) (V3-style)

#### Compound V2-like Protocols

* **`compoundV2Export`**: Creates an adapter for Compound V2-like protocols, taking config parameters and returning an object that tracks fees, revenue, and distribution among holders and suppliers.

  ```typescript
  import { compoundV2Export } from '../helpers/compound';

  // Example for a Compound V2 fork on Ethereum
  export default compoundV2Export({
    reserveFactor: 0.1, // Example: 10% of interest goes to protocol
    markets: {
      [CHAIN.ETHEREUM]: {
        comptroller: '0x123...abc', // Comptroller address
        // ... other market parameters like specific cToken addresses if needed
      }
      // Other chains...
    }
  });
  ```

  Example:

  * [Strike](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/strike/index.ts)

### Token Tracking Helpers

Functions for tracking native and ERC20 token movements.

* **`addTokensReceived`**: Tracks ERC20 token transfers received by specified addresses. Supports filtering by sender/receiver and custom token transformations. Uses indexer first, then logs.

  ```typescript
  import { addTokensReceived } from '../../helpers/token';

  const fetch: any = async (options: FetchOptions) => {
    const dailyFees = await addTokensReceived({
      options,
      tokens: ["0x4200000000000000000000000000000000000006"], // WETH on Base
      targets: ["0xbcb4a982d3c2786e69a0fdc0f0c4f2db1a04e875"] // Treasury
    })

    return { dailyFees, dailyRevenue: dailyFees }
  }
  ```

  Example:

  * [Synthetix](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/synthetix.ts)
* **`addGasTokensReceived`**: Tracks native token transfers (like ETH) received by specified multisig addresses.

  ```typescript
  import { addGasTokensReceived } from '../../helpers/token';

  const fetch = async (options: FetchOptions) => {
    const dailyFees = await addGasTokensReceived({
      options,
      multisigs: ["0x123...abc", "0x456...def"] // Treasury multisig addresses
    });
    
    return { dailyFees, dailyRevenue: dailyFees };
  }
  ```
* **`getETHReceived`**: Tracks native token transfers on EVM chains via Allium DB queries.

  ```typescript
  import { getETHReceived } from '../../helpers/token';

  const fetch = async (options: FetchOptions) => {
    const balances = options.createBalances();
    await getETHReceived({
      options,
      balances,
      target: "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045" // Treasury address
    });
    
    return { dailyFees: balances, dailyRevenue: balances };
  }
  ```

  [Example Implementation - DexTools](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/dextools.ts)
* **`getSolanaReceived`**: Fetches token transfers to specified Solana addresses, allows blacklisting senders/signers.

  ```typescript
  import { getSolanaReceived } from '../../helpers/token';

  const fetch = async (options: FetchOptions) => {
    const dailyFees = options.createBalances();
    await getSolanaReceived({
      options,
      balances: dailyFees,
      target: "9yMwSPk9mrXSN7yDHUuZurAh1sjbJsfpUqjZ7SvVtdco", // Treasury
      blacklists: ["3xxxx..."] // Optional senders to exclude
    });
    
    return { dailyFees, dailyRevenue: dailyFees };
  }
  ```

  Example:

  * [Axiom](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/axiom.ts)

### EVM Data Helpers

Functions for querying EVM logs and indexers.

* **`getLogs`** (Available via `options.getLogs`): Retrieves event logs based on filters (target, signature, topics).

  ```typescript
  const fetch = async (options: FetchOptions) => { // options includes getLogs
    const dailyFees = options.createBalances();
    const logs = await options.getLogs({
      target: "0xcf205808ed36593aa40a44f10c7f7c2f67d4a4d4",
      eventAbi: 'event Trade(address trader, address subject, bool isBuy, uint256 shareAmount, uint256 ethAmount, uint256 protocolEthAmount, uint256 subjectEthAmount, uint256 supply)'
    });
    
    logs.forEach(log => {
      dailyFees.addGasToken(log.protocolEthAmount);
    });
    
    return { dailyFees };
  }
  ```

  [Example Implementation - Ostium](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/ostium/index.ts)
* **`queryIndexer`**: Executes queries against DefiLlama's indexers (transfers, events, etc.).

  ```typescript
  import { queryIndexer } from '../../helpers/indexer';

  const fetch = async (options: FetchOptions) => {
    const transfers = await queryIndexer({
      chain: options.chain,
      fromTimestamp: options.startTimestamp, 
      toTimestamp: options.endTimestamp,
      type: 'Transfer', // Example: query token transfers
      filter: { to: "0x123...abc" } 
    });
    
    const dailyFees = options.createBalances();
    transfers.forEach(t => dailyFees.add(t.token, t.value));
    
    return { dailyFees };
  }
  ```

  [Example Implementation - Sudoswap V2](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/sudoswap-v2.ts)

### Query Engine Helpers

Functions for querying external data platforms.

* **`queryDuneSql`** (Available via `options.queryDuneSql`): Executes SQL queries against Dune Analytics.

  ```typescript
  const fetch = async (options: FetchOptions) => { // options includes queryDuneSql
    const dailyFees = options.createBalances();
    const results = await options.queryDuneSql(`
      SELECT SUM(fee_amount) as fees
      FROM ethereum.transactions
      WHERE to = '0x123...abc'
      AND block_time BETWEEN to_timestamp(${options.startTimestamp}) AND to_timestamp(${options.endTimestamp})`
    );
    
    if (results && results.length > 0) {
      dailyFees.addGasToken(results[0].fees);
    }
    
    return { dailyFees };
  }
  ```

  [Example Implementation - Pumpswap](https://github.com/DefiLlama/dimension-adapters/blob/master/fees/pump-swap/index.ts)
* **`queryAllium`** (Available via `options.queryAllium`): Queries the Allium database.

  ```typescript
  const fetch = async (options: FetchOptions) => { // options includes queryAllium
    const dailyFees = options.createBalances();
    const result = await options.queryAllium(`
      SELECT SUM(value) as revenue
      FROM ethereum.transactions
      WHERE to_address = '0x123...abc'
      AND block_timestamp BETWEEN TO_TIMESTAMP_NTZ(${options.startTimestamp}) AND TO_TIMESTAMP_NTZ(${options.endTimestamp})
    `);
    
    if (result && result.length > 0) {
      dailyFees.addGasToken(result[0].revenue);
    }
    
    return { dailyFees };
  }
  ```

### Chain-Specific Helpers

Helpers tailored for specific chains or L2s.

* **`fetchTransactionFees`** (Available via `options.fetchTransactionFees`): Retrieves total native token transaction fees burned/collected by the network.

  ```typescript
  const fetch = async (options: FetchOptions) => { // options includes fetchTransactionFees
    const dailyFees = await options.fetchTransactionFees(); 
    // Assumes network fees are protocol revenue
    return { dailyFees, dailyRevenue: dailyFees }; 
  }
  ```

### General Helpers

Utility functions for common adapter patterns.

* **`startOfDay`** (Available via `options.startOfDay`): Converts `options.endTimestamp` to 00:00:00 UTC for data sources requiring exact day timestamps.

  ```typescript
  const fetch = async (options: FetchOptions) => {
    const startOfDayTimestamp = options.startOfDay; 
    // Use startOfDayTimestamp in API calls requiring a 00:00:00 timestamp
    // e.g., const data = await fetchAPI(`...?date=${startOfDayTimestamp}`);
    // ...
  }
  ```

### Helper Source Code Reference

You can find the full source code for these helper functions in the DefiLlama GitHub repository:

* [Token Helpers](https://github.com/DefiLlama/dimension-adapters/blob/master/helpers/token.ts) - Contains functions like addTokensReceived, getETHReceived, getSolanaReceived, etc.
* [Uniswap Helpers](https://github.com/DefiLlama/dimension-adapters/blob/master/helpers/uniswap.ts) - Contains uniV2Exports, uniV3Exports
* [Compound Helpers](https://github.com/DefiLlama/dimension-adapters/blob/master/helpers/compoundV2.ts) - Contains compoundV2Export
* [Aave Helpers](https://github.com/DefiLlama/dimension-adapters/blob/master/helpers/aave/index.ts) - Contains aaveExports

## Frequently Asked Questions

### How does DeFiLlama ensure data quality and accuracy?

**Code Review Process**: Each protocol adapter undergoes peer review by llamas through GitHub pull requests. This ensures code quality, data accuracy, and that a consistent methodology is applied to all protocols for the same metrics before any adapter goes live.

**Methodology Consistency**: We maintain a uniform methodology across all protocol adapters and chains. Whenever the methodology evolves, our team propagates the update to every relevant adapter to ensure figures remain fully comparable across protocols.

**Monitoring Systems**: We maintain internal alert systems that detect unusual data spikes, broken adapters, and anomalies across both TVL and dimension adapters (fees/revenue/volume). This allows the team to quickly identify and fix issues.

**Historical Data Integrity**: When protocols add new components (like treasury wallets, new contracts, etc.), we backfill historical data to maintain completeness and accuracy. This ensures users have access to accurate historical insights.

### How we handle data integrity and keep data organic?

**Wash Trading Detection**: We actively identify and remove wash trading volumes to prevent them from undermining legitimate trading data.

**TVL Percentage Rules**: For pools with very low fee percentages (like 0.01%) that enable wash trading, we apply minimum TVL percentage rules. Only volume from pools meeting these thresholds is counted, effectively filtering out wash trading while preserving legitimate activity.

**Chain-Specific Considerations**:

* **Solana**: Due to lower transaction fees that make wash trading more viable, we apply TVL percentage filters to major Solana DEXs while maintaining legitimate volumes
* **BSC**: During farming campaigns that create wash trading incentives for low-liquidity pairs, we remove affected pairs to maintain data integrity

### How can I report data issues or provide feedback?

You can report issues or provide feedback by sending an email to <support@defillama.com>

Llamas regularly review feedback and implement necessary fixes to maintain the highest data quality standards across all adapters.


# Emissions dashboard

How to add your favourite projects token emission schedules to DefiLlama

## **Example**

Throughout the pages in this guide we will refer to the [Liquity emissions adapter](https://github.com/DefiLlama/emissions-adapters/blob/master/protocols/liquity.ts).

## **Format**

Once a day we run all of the protocol files in the emissions adapters repo (listed in `protocols/index.ts` ). Protocol files give us a schedule and metadata for a specified token.

When adding a new emissions schedule to DefiLlama, it's vital to test your code before you submit it. If your code doesn't produce an expected result it won't be accepted, so please read the [Testing section](https://docs.llama.fi/list-your-project/emissions-dashboard/testing).

## How To Contribute Your Code

Just like for TVL adapters, if you'd like to add an emissions schedule to DefiLlama:

1. Fork the [emissions-adapters repo](https://github.com/DefiLlama/emissions-adapters) (button towards the top right of the repo page).
2. Add a new [protocol file ](https://docs.llama.fi/list-your-project/emissions-dashboard/protocol-files)to protocols/ .
3. Make a Pull Request with the changes on your fork, to the main DefiLlama emissions-adapters repo, with a brief explanation of what you changed.
4. Wait for someone to either comment on or merge your Pull Request. There is no need to ask for someone to check your PR as they are monitored regularly.
5. Once your PR has been merged, **please give 24 hours** for the team to load your listing onto the UI.

![prayge](https://cdn.discordapp.com/emojis/1011049613186318376.webp?size=48\&quality=lossless)


# Protocol Files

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


# Emission Sections

Continuing with the Liquity example...

## Manual Entry Functions

90% of the time you'll only need the `manual...` functions (imported on line 1). There are 4 of them:

* manualStep(

  start: unixTimestamp OR date string <- time of the first vest

  stepDuration: unixTimestamp OR date string <- time period between vests

  number: number <- number of discreet unlocks in the vesting schedule

  amount: number <- number of coins emitted **in each** discreet unlock

  dateFormat: string, optional <- if date strings are used, the format can be specified here. Default is "YYYY/MM/DD"

  )
* manualCliff(

  start: unixTimestamp OR date string <- timestamp of the cliff

  amount: number <- number of coins emitted in the cliff

  dateFormat: string, optional <- if date strings are used, the format can be specified here. Default is "YYYY/MM/DD"

  )
* manualLinear(

  start: unixTimestamp OR date string<- start of the linear vesting period

  end: unixTimestamp OR date string <- end of the linear vesting period

  amount: number <- number of coins emitted over the period

  dateFormat: string, optional <- if date strings are used, the format can be specified here. Default is "YYYY/MM/DD"

  )
* manualLog(

  start: unixTimestamp OR date string<- start of the linear vesting period

  end: unixTimestamp OR date string <- end of the linear vesting period

  amount: number <- number of coins emitted over the period

  periodLength: number <- the length in time between each change in rate

  percentDecreasePerPeriod: number <- the regular decrease in emission rate

  dateFormat: string, optional <- if date strings are used, the format can be specified here. Default is "YYYY/MM/DD"

  )

## More Complex Emission Shapes

Sometimes you might need to make more advanced shapes, for example, if the rate of emissions decrease over time. In this example, We created a rewards() function which makes a complex shape out of smaller linear sections (line 9, used on line 33). NB this particular shape could've been done with the manualLog() function.

{% hint style="info" %}
Emissions sections should return real quantities of tokens. Not percentages, and accounting for any token decimals.
{% endhint %}

## On Chain Data

Some protocol files use on-chain data (Aave, Tornado etc). Where possible we like to use on chain data. The time sensitive nature of emissions schedules can make on-chain data more difficult to research and write. If you think using on-chain data is a better option for you, contact us through Discord and we can help out.


# Testing

The most important part

Once you're ready to debug your protocol file, add it to `protocols/index.ts` (preferably in alphabetical order). Run `ts-node utils/test.ts [name of your protocol]` and it should save a `result.png` where you can see the result of your protocol file. Check that the values make sense and it looks like what you expected.

Thanks for reading this guide. If you have any further questions, don't hesitate to reach out on our Discord. We are all very responsive and happy to help.

We always appreciate feedback on our developer experience. If anything seems unintuitive or complicated, let us know and we'll do our best to improve our processes.

<figure><img src="https://2397802182-files.gitbook.io/~/files/v0/b/gitbook-x-prod.appspot.com/o/spaces%2F-MVnGnXr5_eAilN_e5PP%2Fuploads%2Fgit-blob-1edc217db599635fda31bf7041c28df9ba042d2b%2Fpatagonia%20Aug%20&#x27;22.png?alt=media" alt=""><figcaption><p>Bentura and Shaman, Patagonia, August 2021</p></figcaption></figure>


# Oracles TVS

Our TVS methodology is guided by the principle: "If the oracle malfunctions, would assets be lost?"

**Total Value Secured (TVS)** is a metric used to calculate the value secured by each oracle. It estimates the potential financial loss in case an oracle malfunctions or reports incorrect data. The TVS for an oracle is determined by summing the Total Value Locked (TVL) of all protocols dependent on that oracle, which would be susceptible to loss if the oracle fails.

## Methodology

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

**Example:**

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

**Supported type values:**

* **"Primary"**: Main oracle that secures >50% of TVL. If compromised, a majority of funds would be at risk.
* **"Secondary"**: Actively used oracle that secures <50% of TVL.
* **"Fallback"**: Not used under normal conditions; used only if primary/secondary fails.
* **"Aggregator"**: Used alongside other oracles in a combined feed (e.g., median across 3 sources). Failure alone does not cause TVL loss.
* **"RNG"**: Used for randomness only (e.g., in games or lottery apps). No TVL is at risk.
* **"Reference"**: Used for price display or off-chain quoting. Not directly used for critical protocol operations that would result in TVL loss if the oracle fails.

**Required fields:**

* `name`: Name of the oracle provider (e.g., Chainlink, Pyth).
* `type`: Oracle classification as defined above.
* `proof`: At least one link (docs, code, or audit) showing the oracle integration.

**Optional fields:**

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


# Overview

## Google Sheets

### Installation

Open the listing on [Google Workspace Marketplace](https://workspace.google.com/marketplace/app/defillama_sheets/571407189628) to install the add-on.

### Setup

1. **Extensions** → **DefiLlama** → **Open Sidebar**
2. Click **Sign In**
3. Authorize with your defillama account

### Test

```excel
=DEFILLAMA("price", "Bitcoin")
```

***

## Quick Examples

```excel
// Current data
=DEFILLAMA("tvl", "Ethereum")
=DEFILLAMA("fees", "Uniswap", "24h")
=DEFILLAMA("price", "Bitcoin")

// Historical
=DEFILLAMA_HISTORICAL("tvl", "Aave", "2024-01-01")

// Yields
=DEFILLAMA_YIELD("Arbitrum", "USDC", "apy", 10)
=DEFILLAMA_YIELD_TOP_POOLS(20)

// Stablecoins
=DEFILLAMA_STABLECOIN_MCAP()  // Total market cap
=DEFILLAMA_STABLECOIN_MCAP("USDC", "Ethereum")
```

## Next Steps

* [Function Reference](https://docs.llama.fi/spreadsheet-functions/function-reference) - Complete parameter documentation


# Function Reference

## Available Metrics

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

## Core Functions

### DEFILLAMA

Get current metrics for any protocol or chain.

```
DEFILLAMA(metric, name, [timeframe])
```

**Parameters:**

* `metric`: See [Available Metrics](#available-metrics)
* `name`: Protocol or chain name
* `timeframe`: `24h` (default), `7d`, `30d`, `all` (optional) - used for metrics like fees/volume/revenue

**Returns:** Numeric value

**Examples:**

```excel
=DEFILLAMA("tvl", "Ethereum")
=DEFILLAMA("fees", "Uniswap-v2", "24h")
=DEFILLAMA("volume", "GMX", "7d")
```

***

### DEFILLAMA\_HISTORICAL

Get historical data for any metric.

```
DEFILLAMA_HISTORICAL(metric, name, startDate, [endDate])
```

**Parameters:**

* `metric`: See [Available Metrics](#available-metrics)
* `name`: Protocol or chain name
* `startDate`: Date format `yyyy-mm-dd` or numeric date
* `endDate`: Optional, returns array if provided

**Returns:** Single numeric value or 2-column array (dates, values)

**Examples:**

```excel
=DEFILLAMA_HISTORICAL("tvl", "Ethereum", "2024-01-01")
=DEFILLAMA_HISTORICAL("fees", "Uniswap", "2024-01-01", "2024-01-31")
```

***

### DEFILLAMA\_INFO

Get all available metrics for a protocol or chain.

```
DEFILLAMA_INFO(entity)
```

**Parameters:**

* `entity`: Protocol or chain name

**Returns:** 2-column array with metric names and values

**Example:**

```excel
=DEFILLAMA_INFO("Aave")
```

***

## Utility Functions

### DEFILLAMA\_METRICS

List all available metrics.

```
DEFILLAMA_METRICS()
```

## **Returns:** 2-column array with metric names and descriptions

### DEFILLAMA\_CHAINS

List all supported blockchains.

```
DEFILLAMA_CHAINS()
```

**Returns:** 3-column array with chain name, ticker symbol, and TVL

***

### DEFILLAMA\_PROTOCOLS

List all tracked protocols.

```
DEFILLAMA_PROTOCOLS()
```

**Returns:** 5-column array with protocol name, category, symbol, TVL, and market cap

## Yield Functions

### DEFILLAMA\_YIELD

Filter and find yield pools.

```
DEFILLAMA_YIELD([chain], [token], [sortBy], [limit])
```

**Parameters (all optional):**

* `chain`: Blockchain name (e.g., "Ethereum", "Arbitrum")
* `token`: Token symbol (e.g., "USDC", "ETH")
* `sortBy`: `apy` (default), `tvl`, `apyBase`, `apyReward`
* `limit`: Max results (default: 50)

**Returns:** Array with pool name, chain, project, TVL, APY, tokens

**Examples:**

```excel
=DEFILLAMA_YIELD()
=DEFILLAMA_YIELD("Ethereum", "USDC")
=DEFILLAMA_YIELD("", "ETH", "tvl", 10)
```

***

### DEFILLAMA\_YIELD\_POOL

Get detailed information for a specific pool.

```
DEFILLAMA_YIELD_POOL(poolId)
```

**Parameters:**

* `poolId`: Unique pool identifier

**Returns:** Array with pool details (name, chain, TVL, APY breakdown, tokens, risk metrics)

**Example:**

```excel
=DEFILLAMA_YIELD_POOL("747c1d2a-c668-4682-b9f9-296708a3dd90")
```

***

### DEFILLAMA\_YIELD\_TOP\_POOLS

Get top performing yield pools.

```
DEFILLAMA_YIELD_TOP_POOLS([limit])
```

**Parameters:**

* `limit`: Number of pools (default: 20)

**Returns:** Array with top pools sorted by APY

**Example:**

```excel
=DEFILLAMA_YIELD_TOP_POOLS(50)
```

***

### DEFILLAMA\_YIELD\_CHAINS

List available chains for yield filtering.

```
DEFILLAMA_YIELD_CHAINS()
```

**Returns:** Array of chain names available in yield pools

**Example:**

```excel
=DEFILLAMA_YIELD_CHAINS()
```

***

### DEFILLAMA\_YIELD\_PROJECTS

List available projects for yield filtering.

```
DEFILLAMA_YIELD_PROJECTS()
```

**Returns:** Array of project names available in yield pools

***

## Stablecoin Functions

### DEFILLAMA\_STABLECOINS

List all tracked stablecoins.

```
DEFILLAMA_STABLECOINS()
```

**Returns:** Array with stablecoin name, symbol, market cap, price, dominant chain

***

### DEFILLAMA\_STABLECOIN\_MCAP

Get stablecoin market cap.

```
DEFILLAMA_STABLECOIN_MCAP([name], [chain])
```

**Parameters (all optional):**

* `name`: Stablecoin name or symbol (default: "all" for total)
* `chain`: Blockchain filter (default: "all" for aggregate)

**Returns:** Numeric value (market cap in USD)

**Examples:**

```excel
=DEFILLAMA_STABLECOIN_MCAP()
=DEFILLAMA_STABLECOIN_MCAP("USDC")
=DEFILLAMA_STABLECOIN_MCAP("USDT", "Ethereum")
```

***

### DEFILLAMA\_STABLECOIN\_HISTORY

Get historical stablecoin data.

```
DEFILLAMA_STABLECOIN_HISTORY(name, startDate, [endDate], [chain])
```

**Parameters:**

* `name`: Stablecoin name, symbol, or "all"
* `startDate`: Date format `yyyy-mm-dd` or numeric date
* `endDate`: Optional end date (returns array if provided)
* `chain`: Optional blockchain filter (default: "all")

**Returns:** Single value or 2-column array (dates, market caps)

**Examples:**

```excel
=DEFILLAMA_STABLECOIN_HISTORY("USDC", "2024-01-01")
=DEFILLAMA_STABLECOIN_HISTORY("USDT", "2024-01-01", "2024-12-31")
=DEFILLAMA_STABLECOIN_HISTORY("all", "2024-01-01", "2024-12-31", "Ethereum")
```

***


# Data Definitions

### Total Value Locked (TVL)

For protocols: Value of all coins held in smart contracts of the protocol

For chains: Sum of TVL of the protocols in that chain

In traditional finance terms, TVL is similar to Assets Under Management (AUM). It represents the total value of assets that users deposit into a protocol. This is similar to how a fund or bank might report the total value of client deposits or managed assets.

### Fees

Total fees paid by users when using the protocol.

Fees are equivalent to what would traditionally be considered Revenue in most off-chain businesses. They reflect the total amount paid by users for using the service, regardless of where those fees end up. This is the top-line number that shows how much the protocol is facilitating in economic activity.

### Revenue

Subset of fees that the protocol collects for itself, usually going to the protocol treasury, the team or distributed among token holders. This doesn't include any fees distributed to Liquidity Providers.

Revenue, in the way we define it here, is closer to Gross Income in traditional accounting. It’s the portion of fees that the protocol keeps for itself after paying out costs to actors like liquidity providers. This is what goes to the team, the treasury, or tokenholders.

### Token Holder Revenue

Subset of revenue that is distributed to tokenholders by means of buyback and burn, burning fees or direct distribution to stakers.

Token Holder Revenue is similar to Dividends in traditional finance terms. It’s the part of protocol revenue that is returned to tokenholders through staking rewards, fee burns, or direct payouts. Like dividends, this shows how much value the protocol is distributing back to its investors.

### USD Inflows

A protocol's TVL might go down even if more assets are deposited in the scenario where the prices of assets comprising TVL go down, so just looking at the TVL chart is not the best way to see if a protocol is receiving deposits or money is exiting, as that info gets mixed with price movements.

USD Inflows is a metric that fixes that by representing the net asset inflows into a protocol's TVL.

It's calculated by taking the balance difference for each asset between two consecutive days, multiplying that difference by asset price and then summing that for all assets.

If a protocol has all of its TVL in ETH and one day ETH price drops 20% while there are no new deposits or withdrawals, TVL will drop by 20% while USD inflows will be 0$.

### Staked

Value of governance coins that are staked in the protocol's staking system.

### Annual Operational Expenses

Operational costs for salaries, audits... throughout the year. We collect this data mainly from annual protocol reports on their forums, so it's always referencing old data and likely to be outdated up till 1 year.

### Total Raised

Sum of all money raised by the protocol, including VC funding rounds, public sales and ICOs.

### Active Addresses (24h)

Number of unique addresses that have interacted with the protocol directly in the last 24 hours. Interactions are counted as transactions sent directly against the protocol, thus transactions that go through an aggregator or some other middleman contract are not counted here.

The reasoning for this is that this is meant to help measure stickiness/loyalty of users, and users that are interacting with the protocol through another product aren't likely to be sticky.

### Treasury

Value of coins held in ownership by the protocol. By default this excludes coins created by the protocol itself.

In traditional finance, terms, the Treasury is the protocol’s Total Assets. This is what the protocol controls directly, and is often used to fund operations, growth initiatives, or serve as a reserve.

### Token Volume

Sum of value in all swaps to or from that token across all Centralized and Decentralized exchanges tracked by coingecko. Example: for SBR this was all the volume done on SBR/ANY pairs on FTX, Serum...

Data for this metric is imported directly from CoinGecko.

### Token liquidity

Sum of value locked in DEX pools that include that token across all DEXs for which DefiLlama tracks pool data. Example: There's a SOL/SBR pool on Orca (Solana DEX) with 25k of TVL on that pool, so this 25k counts towards the liquidity of SBR.

### Fully Diluted Valuation (FDV)

Fully Diluted Valuation, this is calculated by taking the expected maximum supply of the token and multiplying it by the price. It's mainly used to calculate the hypothetical marketcap of the token if all the tokens were unlocked and circulating.

Data for this metric is imported directly from coingecko.

### Volume

Volume traded on the DEX, this metric is only applicable to protocols that are DEXs (in this case only Saber), and it's just the sum of value of all trades that went through the DEX on a given day.

### Events

This is a manually curated list of events that impacted the protocol. The reason why we display this is just to help the user understand the reason behind changes in the protocol metrics.

Example: When there's a hack that causes a sudden drop in TVL we add an event at that date explaining that a hack was the reason why TVL dropped.

### Median APY

Median APY across DeFi pools tracked by DefiLlama that include a given asset. This is calculated by finding all pools for an asset, then sorting them by APY and finding the median weighted by TVL.

### Contributors

Number of unique github accounts that made at least one commit to a repository in the github organization of a given project.

### Developers

Number of unique github accounts that made at least one commit on three distinct months to a repository in the github organization of a given project.

### Assets (for CEXs)

This includes all the assets that the CEX has under their custody, excluding any assets that are under a different custodian but are credited inside the CEX for use as collateral.


# Custom columns

Craft Your Own Metrics On-the-Fly

Transform your DeFiLlama experience with **Custom Columns**. Go beyond our standard metrics and define your own, turning the protocol table into a personalized analysis powerhouse. Calculate bespoke ratios, track hyper-specific growth rates, combine data points in novel ways, or set conditional flags to instantly spot protocols meeting your criteria – all directly within DeFiLlama.

### Adding Custom Columns

You can access this feature on the main page, at the bottom of the column selection dropdown.

After pressing "Add Custom Column" you'll be able to input name and formula for your custom columns

### Defining Your Columns

* Formula: Input your custom expression here. This field supports a rich syntax leveraging available protocol data, mathematical operators, and curated functions (detailed below). Real-time feedback warns about unrecognized inputs, and a preview shows the calculated result.
* Format: Select the desired display format for your calculated values (`Auto`, `Number`, `USD`, `Percent`, `Boolean (✅/❌)`). "Auto" intelligently handles most types, including rendering boolean results as checkmarks.

### Crafting Formulas

The formula engine supports curated set of powerful operations, giving you flexibility in creating the metrics that you need

**Available Data Fields**

* `mcap`, `tvl`
* `tvlPrevDay`, `tvlPrevWeek`, `tvlPrevMonth`
* `change_1d`, `change_7d`, `change_1m` (TVL changes in decimal format, e.g., `0.05`)
* `fees_24h`, `fees_7d`, `fees_30d`, `fees_1y`, `average_fees_1y`, `cumulativeFees`
* `pf` (Market Cap / Annualized Fees), `ps` (Market Cap / Annualized Revenue)
* `revenue_24h`, `revenue_7d`, `revenue_30d`, `revenue_1y`, `average_revenue_1y`, `cumulativeRevenue`
* `volume_24h`, `volume_7d`, `volumeChange_7d`, `cumulativeVolume`
* `category` (String, e.g., "DEX", "Lending")

{% hint style="info" %}
Not every field is available in all protocols, for example volume is only available to protocol with DEXs category, if a protocol lacks a field your formula depends on, the result will be skipped for that row
{% endhint %}

**Operators** Standard mathematical (`+`, `-`, `*`, `/`, `%`, `^`) and logical (`and`, `or`, `not`) operators are available, along with comparison operators (`==`, `!=`, `>`, `>=`, `<`, `<=`). Use parentheses `()` for grouping. The ternary operator (`condition ? value_if_true : value_if_false`) is supported for conditional expressions.

**Built-in Functions** We provide a focused set of functions relevant for protocol analysis. Autocomplete (`ƒ` prefix) suggests these as you type, and selecting one adds `()` automatically.

* `abs(x)`: Absolute value of x.
* `ceil(x)`: Smallest integer greater than or equal to x (rounds up).
* `floor(x)`: Largest integer less than or equal to x (rounds down).
* `round(x)`: Rounds x to the nearest integer.
* `roundTo(x, n)`: Rounds x to n decimal places. **(Highly useful for ratios)**
* `sqrt(x)`: Square root of x.
* `min(a, b, ...)`: Minimum value from the provided arguments.
* `max(a, b, ...)`: Maximum value from the provided arguments.
* `if(condition, true_val, false_val)`: Returns `true_val` if `condition` is true, else `false_val`. (Ternary `? :` is often cleaner).
* `not(x)`: Logical NOT (inverts a boolean value).

**Conditional Expressions & Flags** Create formulas that evaluate to `true` or `false`. Ideal for flagging protocols meeting specific criteria. With the "Format" set to "Auto" or "Boolean (✅/❌)", these display as intuitive checkmarks.

* Example: `change_7d > 0.1 and revenue_7d > 100000` (Is 7d TVL growth > 10% AND 7d revenue > $100k?) -> ✅ / ❌
* Example: `category == "Lending" and tvl > 50000000` (Is it a Lending protocol with TVL > $50M?) -> ✅ / ❌

**Formatting**

* Use the **Format** dropdown to control the appearance of results (Number, USD, Percent, etc.). "Auto" is often sufficient and handles booleans correctly.

### Use-Case examples

1. High Growth Alert

* Formula: `change_7d > 0.15 and fees_7d > (fees_30d / 30 * 7 * 1.2)`
* This will show you protocols that have >15% gain in the last 7 days and recent 7d fees significantly above prior run rate.

2. Revenue per TVL

* Formula: `revenue_30d / tvl`
* Give you ratio of protocol revenue (for the last 30 days) compared to their TVL

3. Annualized Fee Yield

* Formula: `fees_1y / tvl`
* Measures how well protocol monetizes its TVL


# DAT Methodology

Every other data provider lists a single mNAV number per DAT, but we believe that this can lead to incorrect assumptions, so instead we provide 3 numbers that define a range.

### Why one mNAV number can mislead you

Look at Greenlane Holdings on November 30th, 2025:

| Stat                                     | Value                   |
| ---------------------------------------- | ----------------------- |
| Total BERA holdings                      | \~54.23 million BERA    |
| Treasury value                           | \~54.34 million dollars |
| Share price                              | \~3.38$                 |
| Outstanding Share Count                  | \~4.8 million shares    |
| mNAV (marketcap / crypto treasury value) | 0.33                    |

Looking at this mNAV number you would conclude “Greenlane trades at 0.33 times its crypto treasury. This looks extremely cheap.”

However, the company has many active contracts (that filings indicate are effectively certain to dilute over time / that are very likely to result in future share issuance), and when you account for this future dilution, the total share count that will have a claim on the treasury will be \~35.4m shares, resulting in an mNAV of \~2.42. So you might buy thinking you're getting a heavy discount to the crypto treasury and you're protected when in reality you're buying at \~2.42x premium over the crypto treasury value, very expensive and exposing yourself to a \~60% loss.

To help investors avoid falling into this pitfall, and to provide more accurate metrics on the market, we created 3 versions of mNAV, each using a different share count:

* **Realized mNAV**: The ratio of marketcap to crypto treasury value where marketcap = share price × currently issued shares.
* **Realistic mNAV**: The ratio of marketcap to crypto treasury value, where marketcap uses the economically most probable share count multiplied by the share price.
* **Maximum mNAV**: The ratio of marketcap to crypto treasury value, where the marketcap is based on the fixed-count contractual dilution ceiling times the share price. Covers the case of the maximum number of shares that could be minted based on the current active contracts.

### Definitions

#### Realized mNAV

The ratio of marketcap to crypto treasury value where the marketcap is calculated by multiplying the share price by factual, legal share count today.

Includes all completed share events after the latest filing using the outstanding share count and including all new issuances, settled ATM sales, executed conversions, exercises, repurchases, cancellations, splits, and ADS ratio changes.

It answers:

> “How is the market valuing the crypto treasury on the shares that exist right now?”

#### Realistic mNAV

The ratio of marketcap to crypto treasury value, where the marketcap uses the economically most probable share count multiplied by the share price.

Builds on the fully diluted realized share count, also known as outstanding shares, and adds dilution that is unavoidable under GAAP, such as diluted EPS share count, prefunded warrants, triggered convertibles or earnouts and mandatory conversions.

Uses basic instead of diluted if the company reports a net loss.

It answers:

> “What does valuation look like once unavoidable dilution is priced in?”

#### Maximum mNAV

The ratio of marketcap to crypto treasury value, where the marketcap is based on the fixed-count contractual dilution ceiling times the share price.

Covers all fixed share contracts such as options, warrants, RSUs, PSUs, fixed convertibles, and fixed share earnouts.

Excludes dollar-based programs such as ATMs, shelves and equity lines because these are not fixed share counts, are not guaranteed to be used and are highly price and path dependent.

It answers:

> “What does valuation look like under the full fixed share contractual scenario?”

### Why this three line system is better

* It reveals dilution instead of hiding it inside one opaque denominator.
* It shows the factual baseline, the economic central case and the fixed contract ceiling.
* It maintains one clear numerator and one clear denominator.
* It provides consistent comparability across issuers.
* It prevents errors caused by stale share counts, ATM capacity, ADS ratio drift and vague “fully diluted” claims.

***

### Exact methodology and sourcing to replicate DefiLlama's mNAV

The sections above explain the intuition and definitions behind the three mNAV lines. This section specifies the exact data inputs and calculations used so that DefiLlama’s DAT mNAV can be replicated.

#### 1. mNAV formula and notation

For each dilution bucket `B` (Realized, Realistic, Maximum):

`mNAV_B = (FD shares_B × Share price) ÷ Crypto Treasury Value`

Where:

* `FD shares_B` is the fully diluted share count for bucket `B`.
* `Share price` is the last trade on the primary exchange.
* `Crypto Treasury Value` is the total USD value of crypto tokens the company directly holds.

Numerator:

* `Marketcap_B = FD shares_B × Share price`

Denominator:

* `Crypto Treasury Value`

Interpretation:

* `mNAV_B > 1` → the company trades at a **premium** to its crypto treasury.
* `mNAV_B < 1` → the company trades at a **discount** to its crypto treasury.

#### 2. Crypto Treasury Value

**Crypto Treasury Value** is the total USD value of all crypto tokens the company directly holds on a given date.

Treasury includes:

* Tokens in company-controlled wallets.
* Tokens held with custodians.
* Wrapped assets representing the same economic exposure.
* Staked assets, valued at principal token units (not including future rewards).
* Stablecoins classified as treasury reserves.

**Multi-token treasuries**

If a company holds multiple tokens, each token is valued separately and then summed:

`Crypto Treasury Value = (BTC units × BTC price in USD) + (ETH units × ETH price in USD) + (WLD units × WLD price in USD) + …`

**Not included:**

* Customer assets.
* Cash, bonds, equities, or other non-crypto assets.
* Equity stakes in other publicly traded companies, including other DAT names.

Examples:

* BMNR holding ORBS stock is **not** counted.
* BMNR holding WLD tokens directly **is** counted.

**Token count sourcing**

DefiLlama uses authoritative, up-to-date sources in the following priority order:

1. SEC filings.
2. Company IR pages.
3. Treasury dashboards.
4. Custodian disclosures.
5. Verified wallets.
6. Official press releases via PR Newswire, GlobeNewswire, Business Wire, Accesswire.

**Handling vague language**

When disclosures are not precise:

* “At least 10,000 BTC” → recorded as **10,000 BTC**.
* “Around $1m of ETH” → converted into ETH units using DefiLlama pricing at the reference date.
* “Substantial amount” → ignored unless a quantifiable range can be derived.

If only USD values are disclosed, DefiLlama uses that USD figure directly as part of **Crypto Treasury Value**.

**Token pricing**

DefiLlama uses aggregated, volume-weighted exchange pricing that is consistent across all DefiLlama products.

#### 3. Fully diluted share buckets (FD)

For a given date, **Crypto Treasury Value** is the same across all buckets. The difference between the three mNAV lines comes from the **FD share count used in the numerator** through `Marketcap_B`.

All buckets:

* Adjust for stock splits.
* Adjust for reverse splits.
* Normalize ADS structures and ADS ratio changes.

**FD realized (Shares Outstanding, used for Realized mNAV)**

FD realized corresponds to the **currently existing shares** that have legal claim today.

The FD realized share count is composed of:

* Shares outstanding from the latest filing.
* Plus **completed** corporate actions after that filing:
  * New issuances (including ATM settlements).
  * Executed conversions.
  * Option and warrant exercises.
  * Repurchases and cancellations.
  * Splits and reverse splits.
  * ADS ratio changes.

This FD share count is used as the `FD shares` input when calculating the **Realized mNAV** line.

**FD realistic (GAAP likely dilution, used for Realistic mNAV)**

FD realistic incorporates dilution that is effectively unavoidable under GAAP, starting from FD realized.

The FD realistic share count is composed of:

* FD realized shares.
* Diluted weighted average shares from GAAP EPS.
* Prefunded warrants.
* Earnouts or conversions that filings indicate are certain or already triggered.
* For issuers with a **net loss**, diluted EPS share count is replaced by basic (GAAP rule).

This FD share count is used as the `FD shares` input when calculating the **Realistic mNAV** line.

**FD maximum (fixed share contractual dilution, used for Maximum mNAV)**

FD maximum captures the full fixed-share contractual ceiling, starting from FD realistic.

The FD maximum share count is composed of:

* FD realistic.
* All fixed-share instruments, whether in- or out-of-the-money:
  * Options.
  * Warrants.
  * RSUs.
  * PSUs.
  * Fixed convertibles.
  * Fixed-share earnouts.

Explicitly **excludes**:

* Dollar-denominated ATM capacity.
* Shelf registration capacity.
* Equity lines and similar dollar-based facilities.

These are excluded because they:

* Are not fixed share counts.
* Are not guaranteed to be used.
* Are highly price- and path-dependent.

This FD share count is used as the `FD shares` input when calculating the **Maximum mNAV** line.

#### 4. Equity prices

Share prices are sourced from Yahoo Finance:

* Last traded price.
* On the primary listing exchange.
* Matched as closely as possible to the treasury valuation date used for token pricing.

#### 5. How mNAV is calculated

For each bucket `B`:

1. **Compute Crypto Treasury Value.**\
   Aggregate all directly held tokens at their USD prices.
2. **Compute `Marketcap_B`.**\
   `Marketcap_B = FD shares_B × Share price`.
3. **Compute `mNAV_B`.**\
   `mNAV_B = Marketcap_B ÷ Crypto Treasury Value`.

DefiLlama then publishes three lines:

* `mNAV_realized`
* `mNAV_realistic`
* `mNAV_maximum`

#### 6. Why mNAV may differ from other sources

mNAV values shown on DefiLlama may differ from other dashboards or broker data because:

* DefiLlama **excludes** equity stakes in other DATs from Crypto Treasury Value.
* Token counts can vary across IR pages, filings, custodians and PRs; DefiLlama reconciles and prioritizes sources as described.
* Vague PR language is interpreted **conservatively**.
* Some platforms include ATM capacity in their “fully diluted” share counts; DefiLlama does **not**.
* Some platforms do not normalize for ADS structures or historical splits.
* Pricing sources and reference times can differ.
* Disclosure dates can differ across data vendors.
* The method of calculating “mNAV” or “NAV multiple” can vary by platform and by company.

#### 7. Acronyms

* **DAT**: Digital Asset Treasury
* **Crypto Treasury Value**: USD value of directly held tokens
* **FD**: Fully Diluted
* **FD realized**: Completed events only (shares outstanding plus completed actions)
* **FD realistic**: GAAP likely dilution (FD realized plus unavoidable GAAP dilution)
* **FD maximum**: All fixed-count contractual dilution (FD realistic plus all fixed-share instruments)
* **mNAV**: Market to Net Asset Value multiple
* **ATM**: At The Market program
* **OTM**: Out of the Money
* **ITM**: In the Money
* **EPS**: Earnings Per Share
* **RSU**: Restricted Stock Unit
* **PSU**: Performance Stock Unit
* **ADS**: American Depositary Share


# How to change Ethereum's RPC

To change the RPC endpoint used for Ethereum follow these steps:

1. Enter your MetaMask and click on your RPC endpoint at the top of your MetaMask. By default it says “Ethereum Mainnet.”
2. Click “Add Network”
3. Add the RPC URL you want to use, with a chainID of `1` and currency of `ETH`.
4. Click “Save”

![](https://2397802182-files.gitbook.io/~/files/v0/b/gitbook-x-prod.appspot.com/o/spaces%2F-MVnGnXr5_eAilN_e5PP%2Fuploads%2Fgit-blob-97eb2952f5e31d751f06dd70169cb49c7d67083d%2Fmetamask-add.png?alt=media)


# Add a new RPC endpoint

Send a Pull Request to <https://github.com/DefiLlama/chainlist/blob/main/constants/extraRpcs.js> adding any RPCs to the array of each chain.


# Frequently Asked Questions

Answers to the most Frequently Asked Questions

#### What is DefiLlama?

DefiLlama is the largest TVL aggregator for DeFi (Decentralized Finance). Our data is fully open-source and maintained by a team of passionate individuals and contributors from hundreds of protocols. Our focus is on accurate data and transparency.

#### What is TVL?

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


# Coin Prices API

### How to list a new protocol or coin

1. Fork [this repository](https://github.com/DefiLlama/defillama-server/tree/master/coins)
2. Create a new folder within one of the protocol category folders in \[coins/src/adapters/], with your protocol name. Eg, if you wanted to add an adapter for a yield aggregator called 'yieldAgg', you'd create a folder with the path \[coins/src/adapters/yieldAgg/].
3. Write an adaptor for your protocol (tutorial below), titled \[index.ts]
4. Test your adaptor by logging the output of your getTokenPrices() function in the adapter file, and running `ts-node <PATH TO ADAPTER>` (remember to install dependencies with `npm i` first!)
5. If the DB writes look as expected, submit a PR!

### Adapter Exports

An adapter is just a javascript file that exports an async function that returns an array of database writes, describing the state of a protocol's coins at a given timestamp. Coins follow the following schema (all values are just examples):

```
{
    PK: "asset#ethereum:0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48", // unique identifier showing the chain and address of the token
    SK: 0, // 10 digit unix timestamp, or 0 for current timestamp
    price: 1.45632, 
    adapter: 'aave', // unique adapters identifier, used for traceability inside the database 
    symbol: "USDT", // symbol of the token
    confidence: 0.7, // number 0-1 describing the reliability of the price data (more information below) 
    redirect: 'coingecko#ethereum', // some coins will in theory always have the same price as another token in the DB. In this case a 'redirect' can be used instead of a 'price'. This will usually be undefined
    decimals: 18, // the number of a decimals that a token has      
  };
```

Some notes:

1. The PK may look complicated, but this can be formed for you using the addToDBWritesList() function.
2. All adapters must make a timestamp as input, therefore no effort is required to export timestamp.
3. In some cases, confidence scores can be hardcoded as a value depending on the reliability of a protocol. In other cases (eg where prices are determined by pool weights in Uniswap V2) confidence scores should be:

'a value between 0 and 1, proportional to the cost of manipulating the token's price'

1. The coins database only supports redirects to a depth of 1. Therefore any redirects are likely to point to a 'coingecko#...' entry.

### Adapter Walkthrough

In this section we'll walk through the Euler money market adapter with the goal of learning to write an adapter for a protocol of our choice.

## File structure

In \[/coins/src/adapters/moneyMarkets/] there is a 'euler' folder. This contains all the adapter code specific to Euler.

1. \[abi.json] contains any ABIs for onchain function calls.
2. \[index.ts] where adapter parameters are given, for entering coin data to the database.
3. \[euler.ts] the bulk of the adapter code, where third party data is used to find token price etc.

We can see that \[index.ts] exports a function with the same name as the protocol. This function runs getTokenPrices() from \[euler.ts].

getTokenPrices() uses a variety of functions and libraries to find token prices:

1. Axios is used in fetchFromIpfs(), to fetch market information from IPFS by a REST get call. API calls don't necessarily have to be to IPFS, however we do prefer on-chain data to protocol APIs. Especially for numerical data used to calculate price.
2. The getBlock() utility is used to find the block height of the given chain at the given timestamp. It is worth checking the utils folder for any functions you need that may have already been written.
3. getTokenAndRedirectData() fetches information from the DefiLlama coins database, about coins deposited to the Euler markets.
4. multiCall()is a function from the DefiLlama SDK which allows us to fetch on-chain data from many functions at once. There are lots of examples on how to use the DefiLlama SDK in the DefiLlama/DefiLlama-Adapters repo.

The last part of the adapter code to run is formWrites(). This function is used to create the array returned by the adapter. At this stage of the adapter it is crucial to handle any errors effectively so that faulty data doesn't enter the database. Notice on lines 57 and 64 where unexpected data is excluded from the writes list by returning from the map function.

To test the Euler adapter, we can run `ts-node coins/src/test.ts euler`. If the command successfully logs an array of database writes containing expected data, we're ready to make a PR!


# Pricing

DefiLlama Pro API offers robust tools and insights to enhance your DeFi analytics with premium features. Upgrade today to access advanced endpoints, and higher API limits.

### **Subscription Tiers**

#### **Open** (Free)

The Open plan provides essential access to DefiLlama’s comprehensive DeFi data.

**Features:**

* Access to TVL (Total Value Locked), revenue/fees, and prices.
* Access to **LlamaFeed** for real-time updates.
* Support via public Discord channel.

**API Limits:**

* 10 to 200 requests per minute.

**Docs Page**:

<https://defillama.com/docs/api>

***

#### **Pro** ($300/month)

Unlock the full potential of DefiLlama with the Pro plan, designed for businesses and developers requiring high-performance API access.

**Features:**

* All features of the Open plan.
* Access to all data categories, including unlocks, active users, and token liquidity.
* Priority support for technical assistance.
* Enhanced API performance with Pro API limits.

**API Limits:**

* 1000 requests per minute.
* Up to 1 million API calls per month.

**Docs Page**:

<https://defillama.com/pro-api/docs>

***

***

**Payment Options:**

* Stablecoins
* Credit card through Stripe

**How to Upgrade**

Go to <https://defillama.com/subscription>


