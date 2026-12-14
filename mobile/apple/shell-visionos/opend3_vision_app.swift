// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.
//
// SwiftUI @main App entry point for visionOS.
// Hosts SDL3's UIKit window inside a WindowGroup and declares the mixed
// ImmersiveSpace for the world-locked stereoscopic 3D panel.

import AVFAudio
import CompositorServices
import SwiftUI

@_cdecl("openD3_SetSpatialAudioFront")
func openD3_SetSpatialAudioFront(_ front: Bool) {
    let session = AVAudioSession.sharedInstance()
    do {
        if front {
            try session.setIntendedSpatialExperience(
                .headTracked(soundStageSize: .large, anchoringStrategy: .front))
        } else {
            try session.setIntendedSpatialExperience(
                .headTracked(soundStageSize: .automatic, anchoringStrategy: .automatic))
        }
        openD3_Vision3D_NoteSpatialAudio(front ? 1 : 0)
    } catch {
        openD3_Vision3D_NoteSpatialAudio(-1)
    }
}

final class openD3VisionAppModel: ObservableObject {
    static let shared = openD3VisionAppModel()
    @Published var immersive = false
    @Published var engineRunning = false
}

@_cdecl("openD3_SetEngineRunning")
func openD3_SetEngineRunning(_ running: Bool) {
    DispatchQueue.main.async { openD3VisionAppModel.shared.engineRunning = running }
}

@_cdecl("openD3_SetImmersiveMode")
func openD3_SetImmersiveMode(_ on: Bool) {
    DispatchQueue.main.async { openD3VisionAppModel.shared.immersive = on }
}

struct openD3CompositorConfiguration: CompositorLayerConfiguration {
    func makeConfiguration(capabilities: LayerRenderer.Capabilities,
                           configuration: inout LayerRenderer.Configuration) {
        let wantFoveation = true
        let fov = capabilities.supportsFoveation
        let layouts = capabilities.supportedLayouts(options: fov ? [.foveationEnabled] : [])
        configuration.isFoveationEnabled = fov
        configuration.layout = layouts.contains(.dedicated)
            ? .dedicated
            : (layouts.contains(.layered) ? .layered : .dedicated)
        configuration.colorFormat = capabilities.supportedColorFormats.first ?? .bgra8Unorm_srgb
        configuration.depthFormat = capabilities.supportedDepthFormats.first ?? .depth32Float
        openD3_Vision3D_NoteLayoutCaps(
            layouts.contains(.dedicated) ? 1 : 0,
            layouts.contains(.layered) ? 1 : 0,
            layouts.contains(.shared) ? 1 : 0,
            capabilities.supportsFoveation ? 1 : 0,
            wantFoveation ? 1 : 0,
            fov ? 1 : 0)
    }
}

struct openD3WindowView: UIViewControllerRepresentable {
    func makeUIViewController(context: Context) -> openD3HostViewController {
        openD3HostViewController()
    }
    func updateUIViewController(_ vc: openD3HostViewController, context: Context) {}
}

struct openD3RootView: View {
    @ObservedObject private var model = openD3VisionAppModel.shared
    @Environment(\.openImmersiveSpace) private var openImmersiveSpace
    @Environment(\.dismissImmersiveSpace) private var dismissImmersiveSpace

    var body: some View {
        openD3WindowView()
            .ignoresSafeArea()
            .onOpenURL { url in
                openD3_Apple_HandleURL(url.absoluteString)
            }
            .ornament(visibility: model.engineRunning ? .visible : .hidden,
                      attachmentAnchor: .scene(.bottom), contentAlignment: .top) {
                HStack(spacing: 16) {
                    Button(model.immersive ? LocalizedStringKey("vision3d.exit") : LocalizedStringKey("vision3d.enter")) {
                        openD3_Vision3D_Set(model.immersive ? 0 : 1)
                    }
                    Button {
                        openD3_Apple_ShowSettings()
                    } label: {
                        Image(systemName: "gearshape.fill")
                    }
                    .accessibilityLabel(LocalizedStringKey("chrome.settings"))
                }
                .font(.title3)
                .buttonStyle(.borderless)
                .padding(.horizontal, 20)
                .padding(.vertical, 12)
                .glassBackgroundEffect()
                .opacity(0.85)
                .padding(.top, 14)
            }
            .onChange(of: model.immersive) { _, on in
                Task {
                    if on {
                        let result = await openImmersiveSpace(id: "openD33D")
                        if case .opened = result, openD3_Vision3D_IsOn() == 0 {
                            await dismissImmersiveSpace()
                            openD3_SetSpatialAudioFront(false)
                            openD3_Vision3D_Finalize()
                        } else if case .opened = result {
                            openD3_SetSpatialAudioFront(true)
                            openD3_Vision3D_SpaceOpened()
                        } else {
                            openD3_Vision3D_Set(0)
                        }
                    } else {
                        await dismissImmersiveSpace()
                        openD3_SetSpatialAudioFront(false)
                        openD3_Vision3D_Finalize()
                    }
                }
            }
    }
}

@main
struct openD3VisionApp: App {
    var body: some Scene {
        WindowGroup {
            openD3RootView()
        }
        ImmersiveSpace(id: "openD33D") {
            CompositorLayer(configuration: openD3CompositorConfiguration()) { layerRenderer in
                let renderThread = Thread { openD3_Immersive_Run(layerRenderer) }
                renderThread.name = "openD3-immersive"
                renderThread.stackSize = 2 << 20
                renderThread.start()
            }
        }
        .immersionStyle(selection: .constant(.mixed), in: .mixed)
    }
}
