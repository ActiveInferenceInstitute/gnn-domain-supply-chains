## Perishable stocking with a flexible substitute

When customers accept a substitute, shared capacity can make one product more valuable than its own sales forecast suggests. This experiment compares a substitution-aware order with a model that treats the products independently while observing the same realized shelf inventory. A shop opens with two products and fresh units arrive before demand. Stock from the prior day expires at closing after first-in-first-out consumption. New unsold units can carry over for one day. One product can substitute for the other's unfilled requests after its own customers are served. The environment draws daily demand spikes and a day-level acceptance condition independently.

$$
S= A\min\{(D_1-I_1)_+,(I_2-D_2)_+\}

$$

Here (A) indicates acceptance, (D_i) is requested demand, and (I_i) is available opening stock following the replenishment. Accepted substitutions reduce both preferred-product shortages and leftover substitute stock by (S). Both policies choose integer orders under the same shelf capacity and minimize expected one-day cost. Both assign costs to unmet requests, purchases, expiring stock, and fresh carryover. On the last day, fresh leftovers incur disposal cost. The substitution-aware rule includes the acceptance probability in its forecasts. The comparison rule assumes zero substitution in its forecasts while the simulated consumers retain the same substitution behavior across arms.

We pair shops by demand and acceptance draws. The mechanism setting has substantial substitution acceptance, while the stress condition makes substitution less reliable and couples that change with tighter shelf capacity, more demand spikes and higher disposal cost. The expected benefit is therefore conditional on the spare substitute stock remaining available after native demand. We report cost and the number of requests left unserved after substitution. A field comparison would obtain opening inventory and expiration age by unit, attempted purchases by preferred item, accepted substitutions and disposals, then freeze forecast laws on previous stores before testing matched replenishment cycles. Because the policy uses a single-day objective, it can sacrifice future service for lower current expected cost.
