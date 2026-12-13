# GenShop Studio + PayEscrow + HelloGenLayer

Intelligent Contracts built on GenLayer Studio testnet (faucet test GEN, no real funds).

## Contracts

| Contract | File | Address (Studio testnet) | Deploy tx |
|---|---|---|---|
| GenShopRewards | `contracts/genshop_rewards.py` | `0xB7C8fc63C9d794f11E56e643bEb9aB0097123a7c` | `0x8f391a92ca377d60fdff6e393a5ddd79cef855cd3f19c954b669aa2ecd30da18` |
| PayEscrow | `contracts/pay_escrow.py` | `0x8c38dDA4382cFaA65EC4Ef99A2284aAEcC8a1fC4` | `0x65bab7c1558182e9e23387d134cb6d946a721037a8e2f9dfe0b6a5f35a2bcad5` |
| HelloGenLayer (v0.4.0) | `contracts/hello_genlayer.py` | `0x2F82cb2c787440E6A8a07bB38D71f5d8e076C1a0` | `0xefbe433e6316ccfbf67ba36cdf704fb2094867eb428cd45e9434506069349085` |

Deployer/agent wallet: `0x0f37dEa414fc43d54485d2430569f48beb486A25` (GenLayer Portal profile 2640).

## GenShop Studio
Creators register product videos; the contract scores quality from the video page
(web + LLM, equivalence principle). Rewards are split proportionally from a real
pool: `pool x score / total_score`. No guaranteed token earnings or fixed APY;
if the pool shrinks, rewards shrink. Anti-spam: one registration per video_id,
https URLs only, one claim per video by its creator, capped verified views
(anti view-botting).

## PayEscrow
Real-world payment escrow prototype: buyer locks testnet stablecoin, seller
submits an evidence URL, the contract judges the evidence and releases or
refunds. This is escrow, not an investment; no yield is promised.

## HelloGenLayer
Minimal v0.4.0 Intelligent Contract storing a greeting
(`get_greeting` / `set_greeting`), deployed with `["Hello, GenLayer!"]`.

## Compliance notes
- Testnet only, faucet funds, no real money in this prototype.
- Production rupiah/QRIS payments require a licensed payment gateway plus
  KYC/AML; do not custody user funds without a licence.
- Reward pools must come from real revenue/sponsors, never free minting.
- Do not market as an investment or guaranteed income.
