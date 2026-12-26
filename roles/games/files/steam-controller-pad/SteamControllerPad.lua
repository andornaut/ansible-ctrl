local _, ns = ...

-- The WoW Forever layout in Steam sends these keys. The addon cannot see the pads themselves.
local SELECT_KEY = "CTRL-F11"
local BUTTONS = {
	{ id = "r4", key = "CTRL-F12", name = "R4 (upper right back button)", default = "TOGGLEWORLDMAP" },
	{ id = "l5", key = "SHIFT-F11", name = "L5 (lower left back button)", default = "NONE" },
	{ id = "r5", key = "SHIFT-F12", name = "R5 (lower right back button)", default = "NONE" },
}
local ACTIONS = {
	{ "NONE", "Nothing" },
	{ "TOGGLEWORLDMAP", "Map" },
	{ "OPENALLBAGS", "Bags" },
	{ "TARGETNEARESTENEMY", "Next enemy" },
	{ "TARGETNEARESTFRIEND", "Next friend" },
	{ "TARGETSELF", "Select yourself" },
	{ "ASSISTTARGET", "Select your target's target" },
	{ "INTERACTTARGET", "Use nearest or target" },
	{ "TOGGLEAUTORUN", "Auto-run" },
}
local LEFT_CLICK_CVAR = "interactOnLeftClick"

local frame = CreateFrame("Frame")
local category, pending

-- Bindings and the option below cannot change in combat, so both wait for its end.
local function Apply()
	if InCombatLockdown() then
		pending = true
		return
	end
	pending = nil
	ClearOverrideBindings(frame)
	SetOverrideBinding(frame, true, SELECT_KEY, "TARGETMOUSEOVER")
	for _, button in ipairs(BUTTONS) do
		local action = SteamControllerPadDB[button.id]
		if action ~= "NONE" then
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

local function GetActions()
	local container = Settings.CreateControlTextContainer()
	for _, action in ipairs(ACTIONS) do
		container:Add(action[1], action[2])
	end
	return container:GetData()
end

local function CreateOptions()
	local layout
	category, layout = Settings.RegisterVerticalLayoutCategory("Steam Controller Pad")
	for _, button in ipairs(BUTTONS) do
		local variable = "SteamControllerPad_" .. button.id
		local setting = Settings.RegisterAddOnSetting(category, variable, button.id, SteamControllerPadDB,
			Settings.VarType.String, button.name, button.default)
		Settings.SetOnValueChangedCallback(variable, Apply)
		Settings.CreateDropdown(category, setting, GetActions, "What this button does.")
	end
	Settings.SetupCVarCheckbox(category, LEFT_CLICK_CVAR, INTERACT_ON_LEFT_CLICK_TEXT,
		OPTION_TOOLTIP_INTERACT_ON_LEFT_CLICK)
	local copySetting = Settings.RegisterAddOnSetting(category, "SteamControllerPad_sync", "sync",
		SteamControllerPadCharDB, Settings.VarType.Boolean, "Copy action bars to the gamepad", true)
	Settings.SetOnValueChangedCallback("SteamControllerPad_sync", ns.ScheduleSync)
	Settings.CreateCheckbox(category, copySetting, "Bar 1: RT. Bar 2: LT. Bar 3: LT and RT together. "
		.. "Buttons 1 to 4 go to A, X, Y, B and 5 to 8 to the D-pad: up, right, down, left. "
		.. "Buttons 1 to 4 of bar 4 go to the D-pad without a trigger. "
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
	end
	SteamControllerPadDB = SteamControllerPadDB or {}
	for _, button in ipairs(BUTTONS) do
		SteamControllerPadDB[button.id] = SteamControllerPadDB[button.id] or button.default
	end
	Apply()
	CreateOptions()
	CreateMinimapButton()
	SLASH_STEAMCONTROLLERPAD1 = "/scp"
	SlashCmdList.STEAMCONTROLLERPAD = OpenOptions
end)
