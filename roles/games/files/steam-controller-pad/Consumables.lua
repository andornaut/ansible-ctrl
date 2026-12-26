-- Picks the bag items for the D-pad: what works in combat first, then food and drink.
local _, ns = ...

local requested = {}

-- Returns the best item of each kind, or nil while WoW is still loading item data.
local function FindBest()
	local best, isLoading = {}, false
	local function Offer(kind, id, amount)
		if not best[kind] or amount > best[kind].amount then
			best[kind] = { id = id, amount = amount }
		end
	end
	for bag = 0, NUM_BAG_SLOTS do
		for slot = 1, C_Container.GetContainerNumSlots(bag) do
			local id = C_Container.GetContainerItemID(bag, slot)
			local class, subclass = select(6, C_Item.GetItemInfoInstant(id or 0))
			local _, spell = C_Item.GetItemSpell(id or 0)
			if class == Enum.ItemClass.Consumable and spell then
				local minLevel = select(5, C_Item.GetItemInfo(id))
				local text = (C_Spell.GetSpellDescription(spell) or ""):lower()
				if not minLevel or text == "" then
					-- Asked for once, so an item without a description cannot hold up the others.
					if not requested[id] then
						requested[id] = true
						isLoading = true
						C_Item.RequestLoadItemDataByID(id)
						C_Spell.RequestLoadSpellData(spell)
					end
				elseif minLevel <= UnitLevel("player") then
					local amount = tonumber((text:gsub(",", ""):match("%d+"))) or 0
					if subclass == Enum.ItemConsumableSubclass.Bandage then
						if C_Item.IsUsableItem(id) then
							Offer("bandage", id, amount)
						end
					elseif text:find("restores") then
						local isSeated = text:find("seated")
						if text:find("health") or text:find("life") then
							local isPotion = subclass == Enum.ItemConsumableSubclass.Potion
							Offer(isSeated and "food" or isPotion and "healthPotion" or "healthstone", id, amount)
						end
						if text:find("mana") then
							Offer(isSeated and "drink" or "manaPotion", id, amount)
						end
					end
				end
			end
		end
	end
	if isLoading then
		C_Timer.After(2, ns.ScheduleSync)
		return nil
	end
	return best
end

-- Returns the actions for D-pad up, right, down and left. Health goes up and down, and mana right and left.
function ns.GetConsumables()
	local best = FindBest()
	if not best then
		return nil
	end
	local actions, used = { {}, {}, {}, {} }, {}
	local function Fill(positions, kinds)
		for _, position in ipairs(positions) do
			for _, kind in ipairs(kinds) do
				local item = best[kind]
				if not actions[position].kind and item and not used[item.id] then
					used[item.id] = true
					actions[position] = { kind = "item", id = item.id }
				end
			end
		end
	end
	Fill({ 1, 3 }, { "healthPotion", "healthstone", "bandage", "food" })
	Fill({ 2, 4 }, { "manaPotion", "drink" })
	Fill({ 1, 2, 3, 4 }, { "healthstone", "bandage", "food", "drink" })
	return actions
end
