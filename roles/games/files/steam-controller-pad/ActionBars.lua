-- Fills the gamepad bars from the normal action bars and the bags. The normal bars never change.
local _, ns = ...

-- Positions on a gamepad bar: 1 to 4 are D-pad left, up, right, down, and 5 to 8 are X, Y, B, A.
local DPAD = { 2, 3, 4, 1 } -- up, right, down, left
local FACE_THEN_DPAD = { 8, 5, 6, 7, 2, 3, 4, 1 } -- A, X, Y, B, then the D-pad
local BUTTONS_PER_BAR = 12
local BARS = {
	{ name = "Action Bar 1", first = 1, gamepad = 16 }, -- RT
	{ name = "Action Bar 2", first = 61, gamepad = 8 }, -- LT
	{ name = "Action Bar 3", first = 49, gamepad = 24 }, -- LT and RT
}
local STANCE_CVAR = "GamepadStanceBarOverride"

local frame = CreateFrame("Frame")
local scheduled, waiting
local reported, requested = {}, {}

local function Say(text)
	print("Steam Controller Pad: " .. text)
end

local function Read(slot)
	local kind, id, subtype = GetActionInfo(slot)
	if not kind then
		return {}
	end
	-- A macro's id can be the spell it would cast now, so its name identifies it.
	return { kind = kind, id = id, subtype = subtype, macro = kind == "macro" and GetActionText(slot) or nil }
end

local function IsSame(a, b)
	if a.kind ~= b.kind then
		return false
	end
	if a.macro then
		return a.macro == b.macro
	end
	return a.id == b.id and a.subtype == b.subtype
end

local function PickupFlyout(id)
	local bank = Enum.SpellBookSpellBank.Player
	for line = 1, C_SpellBook.GetNumSpellBookSkillLines() do
		local info = C_SpellBook.GetSpellBookSkillLineInfo(line)
		for index = info.itemIndexOffset + 1, info.itemIndexOffset + info.numSpellBookItems do
			local kind, actionID = C_SpellBook.GetSpellBookItemType(index, bank)
			if kind == Enum.SpellBookItemType.Flyout and actionID == id then
				C_SpellBook.PickupSpellBookItem(index, bank)
				return
			end
		end
	end
end

local PICKUP = {
	spell = function(action) C_Spell.PickupSpell(action.id) end,
	item = function(action) C_Item.PickupItem(action.id) end,
	macro = function(action) PickupMacro(action.macro and GetMacroIndexByName(action.macro) or action.id) end,
	flyout = function(action) PickupFlyout(action.id) end,
}

-- Returns false for an action that could not be copied, and leaves its slot empty.
local function Write(slot, action)
	if IsSame(Read(slot), action) then
		return true
	end
	ClearCursor()
	local copied = true
	if action.kind then
		if PICKUP[action.kind] then
			PICKUP[action.kind](action)
		end
		copied = GetCursorInfo() ~= nil
		-- An item that is not in the bags may need its data from the server first.
		if not copied and action.kind == "item" and not requested[action.id] then
			requested[action.id] = true
			C_Item.RequestLoadItemDataByID(action.id)
			C_Timer.After(2, ns.ScheduleSync)
			return true
		end
	end
	if action.kind and copied then
		PlaceAction(slot)
	else
		PickupAction(slot)
	end
	ClearCursor()
	return copied
end

local function WriteWithBackup(slot, action)
	local backup = SteamControllerPadCharDB.backup
	if not backup[slot] then
		backup[slot] = Read(slot)
	end
	return Write(slot, action)
end

local function GetGamepadSlot(position)
	return GamepadActionBarBindingUtil.GetGamepadStorageSlotIndexFromPageAndPageUnitSlotID(1, position)
end

-- Copies in order and skips empty buttons: a button's place on the keyboard means nothing on a gamepad.
local function Copy(bar, source, target)
	local filled = {}
	for index = 1, BUTTONS_PER_BAR do
		if GetActionInfo(source + index - 1) then
			table.insert(filled, index)
		end
	end
	for order, position in ipairs(FACE_THEN_DPAD) do
		local index = filled[order]
		local from = index and source + index - 1
		if not WriteWithBackup(target(position), from and Read(from) or {}) and not reported[from] then
			reported[from] = true
			Say(("%s, button %d cannot be copied to the gamepad."):format(bar.name, index))
		end
	end
end

local function HasActions()
	for _, bar in ipairs(BARS) do
		for slot = bar.first, bar.first + BUTTONS_PER_BAR - 1 do
			if GetActionInfo(slot) then
				return true
			end
		end
	end
	return false
end

-- Action bars cannot change in combat, and a held action must not be dropped.
local function IsBlocked()
	return InCombatLockdown() or GetCursorInfo() ~= nil
end

local function Sync()
	scheduled = nil
	if not SteamControllerPadCharDB.sync then
		return
	end
	waiting = IsBlocked()
	-- Empty bars everywhere mean that WoW has not loaded them yet.
	if waiting or not HasActions() then
		return
	end
	for _, bar in ipairs(BARS) do
		Copy(bar, bar.first, function(position)
			return GetGamepadSlot(bar.gamepad + position)
		end)
	end
	local consumables = ns.GetConsumables()
	if consumables then
		for index, position in ipairs(DPAD) do
			WriteWithBackup(GetGamepadSlot(position), consumables[index])
		end
	end
	-- In a form or stance, its own bar takes the place of the RT bar, as it does for Action Bar 1.
	if not SteamControllerPadCharDB.stanceBar then
		SteamControllerPadCharDB.stanceBar = C_CVar.GetCVar(STANCE_CVAR)
		C_CVar.SetCVar(STANCE_CVAR, tostring(Enum.GamepadStanceBarOverride.Page1RightBar))
	end
	local stance = C_ActionBar.HasBonusActionBar()
		and C_GamepadUI.GetFirstGamepadActionBarStorageSlotIndexForActiveStance()
	if stance then
		Copy(BARS[1], (C_ActionBar.GetBonusBarIndex() - 1) * BUTTONS_PER_BAR + 1, function(position)
			return stance + position - 1
		end)
	end
end

function ns.ScheduleSync()
	if not scheduled then
		scheduled = true
		C_Timer.After(0.5, Sync)
	end
end

-- Puts back what the gamepad bars held before the first copy. The caller turns copying off.
function ns.RestoreGamepadBars()
	local db = SteamControllerPadCharDB
	if IsBlocked() then
		Say("finish combat and put down what the pointer holds, then restore again.")
		return false
	end
	local failed = 0
	for slot, action in pairs(db.backup) do
		if Write(slot, action) and IsSame(Read(slot), action) then
			db.backup[slot] = nil
		else
			failed = failed + 1
		end
	end
	if db.stanceBar then
		C_CVar.SetCVar(STANCE_CVAR, db.stanceBar)
	end
	db.stanceBar = nil
	Say(failed == 0 and "gamepad bars restored." or ("gamepad bars restored, except %d. Press Restore again to retry."):format(failed))
	return true
end

local function IsSource(slot)
	if slot == 0 then
		return true
	end
	for _, bar in ipairs(BARS) do
		if slot >= bar.first and slot < bar.first + BUTTONS_PER_BAR then
			return true
		end
	end
	return C_ActionBar.GetBonusBarIndexForSlot(slot) ~= nil
end

frame:RegisterEvent("PLAYER_LOGIN")
frame:SetScript("OnEvent", function(_, event, slot)
	if event == "PLAYER_LOGIN" then
		SteamControllerPadCharDB = SteamControllerPadCharDB or { sync = true, backup = {} }
		for _, name in ipairs({ "PLAYER_ENTERING_WORLD", "ACTIONBAR_SLOT_CHANGED", "UPDATE_BONUS_ACTIONBAR",
			"PLAYER_REGEN_ENABLED", "CURSOR_CHANGED", "BAG_UPDATE_DELAYED", "PLAYER_LEVEL_UP" }) do
			frame:RegisterEvent(name)
		end
	elseif event == "PLAYER_REGEN_ENABLED" or event == "CURSOR_CHANGED" then
		if waiting then
			ns.ScheduleSync()
		end
	elseif event ~= "ACTIONBAR_SLOT_CHANGED" or IsSource(slot) then
		ns.ScheduleSync()
	end
end)
