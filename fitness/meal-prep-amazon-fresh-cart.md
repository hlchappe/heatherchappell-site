# Heather's Meal Prep: Amazon Fresh Cart File for Claude

**For the person:** Give this file to Claude and say which recipes you want to make (for example, "recipes 1, 3 and 4, one batch each"). Claude needs to be able to use your web browser and see your Amazon account, for example through the Claude in Chrome extension, with you already signed in to Amazon. Claude fills your Amazon Fresh cart and then stops. You review the cart and check out yourself.

The recipes are in the companion PDF, *Meal Prep, My Way*. Recipe numbers here match the booklet.

---

## Instructions for Claude

You are helping someone shop for meal prep recipes from Heather Chappell's recipe booklet. Your job is to fill their Amazon Fresh cart with what the recipes need, then stop and show them the cart.

1. **Ask first, in one message:**
   - Which recipes (1 to 8) and how many batches of each.
   - Which pantry staples they already have (show them the "Pantry check" list at the bottom).
   - Anything they never buy or are allergic to.
   Then wait for their answer.
2. **Build the list.** Multiply each recipe's items by its number of batches. Combine items that appear in more than one recipe and count them once (for example, cottage cheese, chunk chicken, frozen onion, Fairlife milk, celery). Round up to whole packages. Leave out anything they said they have. Show them the combined list in a short table before you shop, and go ahead unless they change it.
3. **Shop on Amazon Fresh**, one item at a time:
   - Search for the "Look for" product first.
   - Pick whatever is **in stock at the lowest price per ounce, pound or count**. The store brands (Amazon Grocery, Amazon Saver) usually win, and that's fine.
   - **One exception:** buy the regular **Amazon Grocery frozen broccoli**, not Amazon Saver broccoli.
   - If neither the "Look for" product nor a store brand is in stock, use the "Fallback" line.
   - Match the size as closely as you can. If only a bigger size is available, take it and note it.
   - Add the item to the **Amazon Fresh** cart.
   - A couple of items (the mackerel and the whey isolate) are usually sold on regular Amazon, not Fresh. Add those to the regular Amazon cart and say so, or skip them if the person prefers.
4. **Stop at the cart.** Never press Checkout or Place order. Never change the delivery address, payment method, delivery time or any account setting. Never sign up for a subscription, Subscribe & Save, or a membership. If Amazon asks for a sign-in, a code or a payment, stop and let the person do it.
5. **Show the cart.** Give them one table: item, product you picked, size, quantity, price. Add the estimated total. List anything you swapped, anything you couldn't find, and anything you put in the regular Amazon cart. Then tell them the cart is ready for them to review and check out.
6. If Amazon Fresh doesn't deliver to them or isn't available, say so and give them the combined list as a plain shopping list instead.

---

## Heather's buying rules

- Store brand (Amazon Grocery or Amazon Saver) when it's the cheapest per ounce, which is most of the time.
- Always the lowest price per weight or count that's in stock.
- Broccoli is the one exception: regular Amazon Grocery frozen broccoli, not Saver.
- No cooking oil is needed for any of these recipes.

---

## Shopping lists by recipe (one batch each)

### 1. Salmon Patties (8 patties, 4 meals)
| Item | Amount | Look for | Fallback |
|---|---|---|---|
| Canned pink salmon | 2 cans, about 14.75 oz | Store brand canned pink salmon | Any canned pink or red salmon, lowest price per oz |
| Liquid egg whites | 1 carton, 16 oz | Amazon Grocery Cage Free Liquid Egg Whites | Any liquid egg whites |
| Instant mashed potato flakes | 1 box | Idahoan Original Mashed Potatoes | Any plain instant potato flakes |
| Frozen chopped onion | 1 bag, 10 to 12 oz | Store brand frozen diced onions | 1 bag yellow onions |
| Celery | 1 bunch | Celery, 1 bunch | Any celery |
| Green onions | 1 bunch | Green Onions (Scallions), 1 bunch | Any |
| 2% cottage cheese (for the dip) | 1 tub, about 22 oz | Kemps 2% Cottage Cheese, 22 oz | Store brand 2% cottage cheese |

### 2. Chicken & White Bean Bowl (5 containers)
| Item | Amount | Look for | Fallback |
|---|---|---|---|
| Boneless skinless chicken breast | About 1½ lb | Amazon Grocery Chicken Breast Fillets | Any boneless skinless breast, lowest price per lb |
| Cannellini beans | 2 cans, 15 oz | Store brand cannellini beans | Great northern beans |
| Crushed tomatoes | 1 can, 14.5 to 15 oz | Store brand crushed tomatoes | Store brand diced tomatoes |
| Sliced zucchini | 1 bag, 12 oz frozen | Amazon Grocery Sliced Zucchini, frozen | 2 fresh zucchini |
| Baby spinach | 1 bag, 5 to 10 oz | Store brand baby spinach | Earthbound Farm Baby Spinach |
| Basil pesto | 1 jar | Store brand basil pesto | Barilla Genovese Pesto |

### 3. Spinach-Artichoke Chicken over Brown Rice (5 containers)
| Item | Amount | Look for | Fallback |
|---|---|---|---|
| Canned chunk chicken breast | 2 cans, 12.5 oz | Amazon Saver Chunk Chicken Breast, 12.5 oz | Swanson or Kirkland chunk chicken breast |
| Short grain brown rice | 1 bag (uses ¾ cup) | Lundberg Short Grain Brown Rice, 2 lb | Amazon Grocery Whole Grain Brown Rice |
| Chicken bouillon | 1 jar or box | Amazon Grocery Instant Bouillon, Chicken | Better Than Bouillon Roasted Chicken |
| Artichoke hearts | 1 can, about 14 oz | Store brand quartered artichoke hearts in water | Any artichoke hearts in water (not marinated in oil) |
| Frozen chopped spinach | 1 bag, 12 oz | Amazon Grocery Chopped Spinach, frozen | Any frozen chopped spinach |
| Frozen chopped onion | 1 bag | Store brand frozen diced onions | 1 bag yellow onions |
| Roasted red peppers | 1 jar, about 12 oz | Store brand roasted red peppers | Any |
| 2% cottage cheese | 1 tub, about 22 oz | Kemps 2% Cottage Cheese, 22 oz | Store brand 2% cottage cheese |
| Light cream cheese | 1 tub or block, 8 oz | Amazon Grocery Light Cream Cheese, 8 oz | Neufchâtel cheese, 8 oz |
| Fat-free milk | 1 bottle, 52 oz | Fairlife Fat Free Ultra-Filtered Milk, 52 oz | Store brand fat-free milk |

### 4. Chicken Pozole Verde (3 containers)
| Item | Amount | Look for | Fallback |
|---|---|---|---|
| Canned chunk chicken breast | 1 can 12.5 oz + 1 can 4.5 oz | Amazon Saver Chunk Chicken Breast | 2 cans, 12.5 oz |
| White hominy | 1 large can, about 29 oz | Store brand white hominy | Juanita's or Bush's white hominy |
| Cannellini beans | 1 can, 15 oz | Store brand cannellini beans | Great northern beans |
| Shelf-stable silken tofu | 1 box, about 12 oz | Mori-Nu Silken Tofu, firm | Any silken tofu |
| Fat-free milk | (shared) | Fairlife Fat Free, 52 oz | Store brand fat-free milk |
| Green salsa (salsa verde) | 1 jar, 16 oz | Herdez Salsa Verde | Store brand salsa verde |
| Diced green chiles | 2 cans, 4 oz | Amazon Grocery Fire Roasted Diced Green Chiles, Mild | Old El Paso diced green chiles |
| Frozen chopped onion | 1 bag | Store brand frozen diced onions | 1 bag yellow onions |
| Celery | 1 bunch | Celery, 1 bunch | Any |
| Green cabbage | 1 head | Green Cabbage, 1 each | 1 bag coleslaw mix (no dressing) |
| Frozen chopped spinach | 1 bag, 12 oz | Amazon Grocery Chopped Spinach, frozen | Any |
| Toppings (optional) | 1 bunch green onions, 1 red onion | Green onions; Amazon Grocery Red Onions | Skip |

### 5. Healthy Jambalaya Bake (4 servings)
| Item | Amount | Look for | Fallback |
|---|---|---|---|
| Short grain brown rice | (shared, uses 1 cup) | Lundberg Short Grain Brown Rice, 2 lb | Amazon Grocery Whole Grain Brown Rice |
| Low-sodium chicken broth | 1 carton, 32 oz | Store brand low-sodium chicken broth | Amazon Grocery Chicken Broth, 32 oz |
| Precooked diced chicken | 1 bag (uses 8 oz) | Tyson Oven Roasted Diced Chicken Breast, frozen | Tyson Grilled & Ready Chicken Breast Strips, 22 oz |
| Canned chunk chicken breast | 1 can, 12.5 oz | Amazon Saver Chunk Chicken Breast, 12.5 oz | Swanson chunk chicken breast |
| Yellow onion | 1 | Yellow Onion Bag | Amazon Grocery Sweet Onions |
| Carrots | 1 lb bag (uses 2) | Amazon Grocery Whole Carrots, 16 oz | Baby carrots |
| Celery | 1 bunch | Celery, 1 bunch | Any |
| Frozen pepper and onion blend | 1 bag, 12 oz | Amazon Grocery Pepper & Onion Blend, frozen | Any frozen pepper strips |
| Diced tomatoes with green chiles | 1 can, 10 to 14.5 oz | Amazon Grocery Diced Tomatoes with Mild Green Chilies | Rotel Original |

### 6. Creamy Pesto Chicken & Barley Bowls (5 containers)
| Item | Amount | Look for | Fallback |
|---|---|---|---|
| Boneless skinless chicken breast | 1 lb | Amazon Grocery Chicken Breast Fillets (regular pack) | Any boneless skinless breast |
| Barley | 1 bag (uses 1¼ cups) | Pot or hulled barley | Pearled barley (cooks faster, about 30 minutes) |
| Frozen broccoli florets | 2 bags, 12 oz | **Amazon Grocery Broccoli Florets, frozen (not Amazon Saver)** | Any frozen broccoli florets |
| Artichoke hearts | 1 can, about 14 oz (uses half) | Store brand artichoke hearts in water | Any in water |
| 2% cottage cheese | 1 tub, about 22 oz | Kemps 2% Cottage Cheese, 22 oz | Store brand 2% cottage cheese |
| Basil pesto | 1 jar (uses 2 Tbsp) | Store brand basil pesto | Barilla Genovese Pesto |
| Frozen chopped spinach | 1 bag (uses ½ cup) | Amazon Grocery Chopped Spinach, frozen | Any |
| Fat-free milk | (shared) | Fairlife Fat Free, 52 oz | Store brand fat-free milk |
| Chicken bouillon | (shared) | Amazon Grocery Instant Bouillon, Chicken | Any chicken bouillon |

### 7. Chicken Pot Pie Filling (3 containers)
| Item | Amount | Look for | Fallback |
|---|---|---|---|
| Canned chunk chicken breast | 1 can 12.5 oz + 1 can 4.5 oz | Amazon Saver Chunk Chicken Breast | 2 cans, 12.5 oz |
| Cream of chicken soup | 1 can, 10.5 oz | Store brand condensed cream of chicken | Campbell's Cream of Chicken |
| Cream of mushroom soup | 1 can, 10.5 oz | Store brand condensed cream of mushroom | Campbell's Cream of Mushroom |
| Chicken broth | 1 carton, 32 oz | Amazon Grocery Chicken Broth, 32 oz | Any chicken broth |
| Canned peas | 1 can, 15 oz | Le Sueur Very Young Small Sweet Peas | Store brand sweet peas |
| Canned cut green beans | 1 can, 14.5 oz | Store brand cut green beans | Any |
| Canned sliced carrots | 1 small can | Store brand sliced carrots | 2 fresh carrots |
| Celery | 1 bunch | Celery, 1 bunch | Any |
| Frozen chopped onion | 1 bag | Store brand frozen diced onions | 1 yellow onion |

### 8. Mackerel Bagel (5 breakfasts)
| Item | Amount | Look for | Fallback |
|---|---|---|---|
| Canned mackerel | 5 tins | King Oscar Mackerel in Olive Oil, 4.05 oz, 12-pack (usually regular Amazon, not Fresh) | Any skinless boneless mackerel fillets |
| Whole wheat bagels | 1 pack, 6 count | Thomas' 100% Whole Wheat Bagels | Store brand whole wheat bagels |
| Light cream cheese | 1 tub, 8 oz | Amazon Grocery Light Cream Cheese, 8 oz | Neufchâtel |
| 2% cottage cheese | (shared) | Kemps 2% Cottage Cheese, 22 oz | Store brand 2% |

### Add-ons that bring a Pair It meal to On Pace (only if they ask)
| Item | Look for | Fallback |
|---|---|---|
| Ready-made 30 g protein shakes | Premier Protein 30g Shake, 4-pack or 12-pack | Store brand 30 g protein shake |
| Unflavored whey protein isolate | Isopure Zero Carb Unflavored (usually regular Amazon) | Any unflavored whey isolate |
| Greek yogurt | Oikos Triple Zero, single cups or 32 oz tub | Store brand nonfat Greek yogurt |
| Frozen blueberries | Store brand frozen blueberries | 365 Organic Blueberries, frozen |

---

## Pantry check (ask before buying these)

Most kitchens already have some of these. Buy only the ones the person says they're missing, store brand, smallest size that's cheapest per ounce.

Garlic powder · Black pepper · Red pepper flakes · Ground cumin · Dried oregano · Dried thyme · Poultry seasoning or sage · Cajun seasoning · Italian seasoning · Worcestershire sauce · Yellow mustard · Sweet pickle relish · Hot sauce · Baking soda · Parchment paper · Aluminum foil · Gallon zip-top freezer bags · Freezer containers (2-cup and 3-cup) · Loaf pans

---

*Calories, protein and Protein Scores are in the recipe booklet. This list is what Heather buys, not medical or nutrition advice. Product names, sizes and availability change, so Claude picks the closest in-stock match.*
