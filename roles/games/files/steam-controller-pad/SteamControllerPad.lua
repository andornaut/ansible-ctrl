local _, ns = ...

-- The WoW Forever layout in Steam sends these keys. The addon cannot see the pads themselves.
local SELECT_KEY = "CTRL-F11"
local BUTTONS = {
	{ id = "a", key = "[", name = "A without a trigger", default = "TARGETMOUSEOVER", onScreen = 4 },
	{ id = "y", key = "NUMPADMULTIPLY", name = "Y without a trigger", default = "JUMP", onScreen = 2 },
	{ id = "r4", key = "CTRL-F12", name = "R4 (upper right back button)", default = "TOGGLEWORLDMAP" },
	{ id = "l5", key = "SHIFT-F11", name = "L5 (lower left back button)", default = "TRAVEL" },
	{ id = "r5", key = "SHIFT-F12", name = "R5 (lower right back button)", default = "OPENALLBAGS" },
}
local ACTIONS = {
	{ "NONE", "Nothing" },
	{ "TOGGLEWORLDMAP", "Map" },
	{ "OPENALLBAGS", "Bags" },
	{ "TRAVEL", "Travel" },
	{ "JUMP", "Jump" },
	{ "TARGETMOUSEOVER", "Select under the pointer" },
	{ "TOGGLECHARACTER0", "Character" },
	{ "TOGGLESPELLBOOK", "Spellbook" },
	{ "TARGETNEARESTENEMY", "Next enemy" },
	{ "TARGETNEARESTFRIEND", "Next friend" },
	{ "TARGETSELF", "Select yourself" },
	{ "ASSISTTARGET", "Select your target's target" },
	{ "INTERACTTARGET", "Use nearest or target" },
	{ "TOGGLEAUTORUN", "Auto-run" },
}
local TARGET_MENU = { "TARGETMENU", "Target menu (WoW's own)" } -- For Y only
local TRAVEL_SPELLS = { 783, 2645 } -- Travel Form, Ghost Wolf
local LEFT_CLICK_CVAR = "interactOnLeftClick"

local frame = CreateFrame("Frame")
local category, pending
local mountButton = CreateFrame("Button", "SteamControllerPadMountButton")
mountButton:SetScript("OnClick", function()
	if IsMounted() then
		Dismount()
	else
		C_MountJournal.SummonByID(0) -- A random favorite
	end
end)

local function HasMount()
	for _, id in ipairs(C_MountJournal.GetMountIDs()) do
		-- An owned mount can need a higher level. Being indoors now does not matter.
		if select(11, C_MountJournal.GetMountInfoByID(id)) and C_MountJournal.GetMountUsabilityByID(id, false) then
			return true
		end
	end
	return false
end

-- Binds the best way to travel that the character has now.
local function BindTravel(key)
	if HasMount() then
		SetOverrideBindingClick(frame, true, key, mountButton:GetName())
		return
	end
	for _, spell in ipairs(TRAVEL_SPELLS) do
		if C_SpellBook.IsSpellKnown(spell) then
			SetOverrideBindingSpell(frame, true, key, C_Spell.GetSpellName(spell))
			return
		end
	end
	SetOverrideBinding(frame, true, key, "TOGGLEAUTORUN")
end

-- WoW reserves A and Y without a trigger and blocks addons from giving them protected actions such as jumping. The
-- Steam layout therefore sends a key along with each, and this stops WoW's own action.
local originalClicks = {}
local function SetOnScreenButton(button)
	local widget = GamepadMainActionBarFrame.PageUnit.actionBars.topBar.Right["ActionButton" .. button.onScreen]
	local icon = widget.SpecialActionIcon
	local function UpdateIcon()
		local action = SteamControllerPadDB[button.id]
		if action == "JUMP" then
			icon:SetAtlas("gamepad-ability-icon-jump")
		elseif action == "TARGETMOUSEOVER" then
			icon:SetTexture("Interface\\Cursor\\Point")
		elseif action == TARGET_MENU[1] then
			icon:SetAtlas(UnitExists("target") and "crosshair_inspect_32" or "crosshair_unableinspect_32")
		else
			icon:SetTexture(nil)
		end
	end
	if not originalClicks[button.id] then
		originalClicks[button.id] = widget:GetScript("OnClick")
		-- WoW sets its own icon again whenever the target changes.
		local isChanging = false
		hooksecurefunc(icon, "SetAtlas", function()
			if not isChanging then
				isChanging = true
				UpdateIcon()
				isChanging = false
			end
		end)
	end
	widget:SetScript("OnClick", SteamControllerPadDB[button.id] == TARGET_MENU[1] and originalClicks[button.id]
		or function(self, _, down) self:ApplyPressedStyle(down) end)
	UpdateIcon()
end

-- The buttons and the option below cannot change in combat, so both wait for its end.
local function Apply()
	if InCombatLockdown() then
		pending = true
		return
	end
	pending = nil
	ClearOverrideBindings(frame)
	SetOverrideBinding(frame, true, SELECT_KEY, "TARGETMOUSEOVER")
	for _, button in ipairs(BUTTONS) do
		if button.onScreen then
			SetOnScreenButton(button)
		end
		local action = SteamControllerPadDB[button.id]
		if action == "TRAVEL" then
			BindTravel(button.key)
		elseif action ~= "NONE" and action ~= TARGET_MENU[1] then
			SetOverrideBinding(frame, true, button.key, action)
		end
	end
	-- Once per account: with the option on, the click that follows a pad press also uses the target.
	if not SteamControllerPadDB.leftClickCleared then
		C_CVar.SetCVar(LEFT_CLICK_CVAR, "0")
		if C_CVar.GetCVar(LEFT_CLICK_CVAR) == "0" then
			SteamControllerPadDB.leftClickCleared = true
			print("Steam Controller Pad: a single click now only selects. /scp opens the options.")
		end
	end
end

-- A dropdown would suit this, but in WoW's gamepad mode opening one that an addon made breaks later actions and
-- offers to disable the addon. These buttons step through the choices instead.
local function CreateStepButton(button)
	local choices = { unpack(ACTIONS) }
	if button.id == "y" then
		table.insert(choices, TARGET_MENU)
	end
	local function GetIndex()
		for index, choice in ipairs(choices) do
			if choice[1] == SteamControllerPadDB[button.id] then
				return index
			end
		end
		return 1
	end
	local initializer
	initializer = CreateSettingsButtonInitializer(button.name, choices[GetIndex()][2], function(widget)
		local choice = choices[GetIndex() % #choices + 1]
		SteamControllerPadDB[button.id] = choice[1]
		initializer.data.buttonText = choice[2]
		widget:SetText(choice[2])
		Apply()
	end, "Press for the next choice. Travel is your mount, else Travel Form or Ghost Wolf, else auto-run.", true)
	return initializer
end

local function CreateOptions()
	local layout
	category, layout = Settings.RegisterVerticalLayoutCategory("Steam Controller Pad")
	for _, button in ipairs(BUTTONS) do
		layout:AddInitializer(CreateStepButton(button))
	end
	local copySetting = Settings.RegisterAddOnSetting(category, "SteamControllerPad_sync", "sync",
		SteamControllerPadCharDB, Settings.VarType.Boolean, "Fill the gamepad bars", true)
	Settings.SetOnValueChangedCallback("SteamControllerPad_sync", ns.ScheduleSync)
	Settings.CreateCheckbox(category, copySetting, "Bar 1: RT. Bar 2: LT. Bar 3: LT and RT together. "
		.. "The first 8 abilities on each go to A, X, Y, B, then D-pad up, right, down, left. "
		.. "The D-pad without a trigger gets potions, bandages, food and drink from your bags. "
		.. "Changes made on the gamepad bars are overwritten. This character only.")
	layout:AddInitializer(CreateSettingsButtonInitializer("Gamepad bars", "Restore", function()
		if ns.RestoreGamepadBars() then
			copySetting:SetValue(false)
		end
	end, "Stops copying and puts back what the gamepad bars held before.", true))
	Settings.RegisterAddOnCategory(category)
end

local function OpenOptions()
	if InCombatLockdown() then
		print("Steam Controller Pad: the options open after combat.")
		return
	end
	Settings.OpenToCategory(category:GetID())
end

local function CreateMinimapButton()
	local button = CreateFrame("Button", "SteamControllerPadMinimapButton", Minimap)
	button:SetSize(31, 31)
	button:SetFrameStrata("MEDIUM")
	button:SetFrameLevel(8)
	button:SetHighlightTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight")
	local icon = button:CreateTexture(nil, "ARTWORK")
	icon:SetSize(19, 19)
	icon:SetPoint("CENTER")
	icon:SetTexture("Interface\\AddOns\\SteamControllerPad\\Icon")
	local border = button:CreateTexture(nil, "OVERLAY")
	border:SetSize(53, 53)
	border:SetPoint("TOPLEFT")
	border:SetTexture("Interface\\Minimap\\MiniMap-TrackingBorder")

	local function Place()
		local angle = SteamControllerPadDB.minimapAngle or math.rad(200)
		local radius = Minimap:GetWidth() / 2 + 8
		button:ClearAllPoints()
		button:SetPoint("CENTER", Minimap, "CENTER", math.cos(angle) * radius, math.sin(angle) * radius)
	end
	button:RegisterForDrag("LeftButton")
	button:SetScript("OnDragStart", function()
		button:SetScript("OnUpdate", function()
			local x, y = GetCursorPosition()
			local scale = Minimap:GetEffectiveScale()
			local centerX, centerY = Minimap:GetCenter()
			SteamControllerPadDB.minimapAngle = math.atan2(y / scale - centerY, x / scale - centerX)
			Place()
		end)
	end)
	button:SetScript("OnDragStop", function() button:SetScript("OnUpdate", nil) end)
	button:SetScript("OnClick", OpenOptions)
	button:SetScript("OnEnter", function()
		GameTooltip:SetOwner(button, "ANCHOR_LEFT")
		GameTooltip:SetText("Steam Controller Pad")
		GameTooltip:AddLine("Click for options. Drag to move.", 1, 1, 1)
		GameTooltip:Show()
	end)
	button:SetScript("OnLeave", function() GameTooltip:Hide() end)
	Place()
end

frame:RegisterEvent("PLAYER_LOGIN")
frame:RegisterEvent("PLAYER_REGEN_ENABLED")
frame:SetScript("OnEvent", function(_, event)
	if event == "PLAYER_REGEN_ENABLED" then
		if pending then
			Apply()
		end
		return
	elseif event ~= "PLAYER_LOGIN" then
		Apply()
		return
	end
	SteamControllerPadDB = SteamControllerPadDB or {}
	-- CLEANUP (added 2026-12-25): L5 and R5 were saved as unused before they had defaults. Remove once every
	-- account has logged in with version 5.0.
	if not SteamControllerPadDB.y then
		SteamControllerPadDB.l5, SteamControllerPadDB.r5 = nil, nil
	end
	for _, button in ipairs(BUTTONS) do
		SteamControllerPadDB[button.id] = SteamControllerPadDB[button.id] or button.default
	end
	Apply()
	CreateOptions()
	CreateMinimapButton()
	frame:RegisterEvent("SPELLS_CHANGED")
	frame:RegisterEvent("NEW_MOUNT_ADDED")
	frame:RegisterEvent("PLAYER_LEVEL_UP")
	SLASH_STEAMCONTROLLERPAD1 = "/scp"
	SlashCmdList.STEAMCONTROLLERPAD = OpenOptions
end)
