// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.
//
// App Intents & Shortcuts for iOS, iPadOS, and visionOS.
// All intents route exclusively through openD3_Apple_HandleURL() so URL links
// and Siri/Shortcuts share one validated allowlist and engine startup queue.

import AppIntents
import Foundation

@available(iOS 16.0, visionOS 1.0, *)
struct openD3PlayIntent: AppIntent {
    static var title: LocalizedStringResource = "Play Quake 4"
    static var description = IntentDescription("Opens openD3.")
    static var openAppWhenRun: Bool = true

    @MainActor
    func perform() async throws -> some IntentResult {
        openD3_Apple_HandleURL("opend3://")
        return .result()
    }
}

@available(iOS 16.0, visionOS 1.0, *)
struct openD3ContinueIntent: AppIntent {
    static var title: LocalizedStringResource = "Continue"
    static var description = IntentDescription("Loads your newest savegame, or opens openD3 if none exists.")
    static var openAppWhenRun: Bool = true

    @MainActor
    func perform() async throws -> some IntentResult {
        openD3_Apple_HandleURL("opend3://continue")
        return .result()
    }
}

@available(iOS 16.0, visionOS 1.0, *)
struct openD3LoadMapIntent: AppIntent {
    static var title: LocalizedStringResource = "Load Map"
    static var description = IntentDescription("Loads a map by name, such as game/airdefense1 or mp/q4dm1.")
    static var openAppWhenRun: Bool = true

    @Parameter(title: "Map", requestValueDialog: "Which map?")
    var map: String

    @MainActor
    func perform() async throws -> some IntentResult {
        let trimmed = map.trimmingCharacters(in: .whitespacesAndNewlines)
        let encoded = trimmed.addingPercentEncoding(withAllowedCharacters: .urlPathAllowed) ?? ""
        openD3_Apple_HandleURL("opend3://map/\(encoded)")
        return .result()
    }
}

@available(iOS 16.0, visionOS 1.0, *)
struct openD3Shortcuts: AppShortcutsProvider {
    static var appShortcuts: [AppShortcut] {
        AppShortcut(
            intent: openD3PlayIntent(),
            phrases: [
                "Play Quake 4 in \(.applicationName)",
                "Play \(.applicationName)"
            ],
            shortTitle: "Play Quake 4",
            systemImageName: "gamecontroller.fill"
        )
        AppShortcut(
            intent: openD3ContinueIntent(),
            phrases: [
                "Continue in \(.applicationName)",
                "Continue my game in \(.applicationName)"
            ],
            shortTitle: "Continue",
            systemImageName: "play.fill"
        )
        AppShortcut(
            intent: openD3LoadMapIntent(),
            phrases: [
                "Load a map in \(.applicationName)"
            ],
            shortTitle: "Load Map",
            systemImageName: "map.fill"
        )
    }
}
