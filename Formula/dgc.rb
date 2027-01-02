class Dgc < Formula
  desc "Draw Mermaid, PlantUML and Graphviz diagrams, and turn data into charts"
  homepage "https://thorfuchs.github.io/Swift-Diagram-Engine/"
  # macOS: signed with a Developer ID and notarized by Apple. Linux is set below.
  url "https://github.com/ThorFuchs/Swift-Diagram-Engine/releases/download/0.17.0/dgc-0.17.0-macos-arm64.tar.gz"
  sha256 "528fd273251d30b926136a5156355eddd0ee4a66889c754566251f739d4569c6"
  license "Apache-2.0"

  livecheck do
    url :stable
    strategy :github_latest
  end

  on_macos do
    depends_on arch: :arm64
    depends_on macos: :sequoia
  end

  on_linux do
    on_arm do
      url "https://github.com/ThorFuchs/Swift-Diagram-Engine/releases/download/0.17.0/dgc-0.17.0-linux-arm64.tar.gz"
      sha256 "c488a3bec54a76bb883f5072369f845a6b468445da9865e9a3b1ae470717f1d2"
    end
    on_intel do
      url "https://github.com/ThorFuchs/Swift-Diagram-Engine/releases/download/0.17.0/dgc-0.17.0-linux-x86_64.tar.gz"
      sha256 "8dd237c72e05b52696d3bee9098f05eb2a157ac7e5464fb83d14084323d634cd"
    end
  end

  def install
    # The program finds its catalogue, fonts and maps next to itself, so they stay together.
    libexec.install "bin"
    bin.install_symlink libexec/"bin/dgc"
    bin.install_symlink libexec/"bin/dgc" => "diagram-engine"
    prefix.install "Licenses"

    # Every script completes both names; bash and fish look it up by the name of the file.
    generate_completions_from_executable(bin/"dgc", "completions")
    bash_completion.install_symlink bash_completion/"dgc" => "diagram-engine"
    fish_completion.install_symlink fish_completion/"dgc.fish" => "diagram-engine.fish"
  end

  test do
    assert_equal "dgc #{version}\n", shell_output("#{bin}/dgc --version")
    assert_equal "dgc #{version}\n", shell_output("#{bin}/diagram-engine --version")

    # The catalogue and its recipes are next to the program.
    system bin/"dgc", "document", "keyed-measures/bar/grouped-column", "--output", "sales.json"
    system bin/"dgc", "check", "sales.json"
    assert_match "$schema", shell_output("#{bin}/dgc project sales.json --engine vega-lite --source-only")
    (testpath/"broken.json").write "{"
    shell_output("#{bin}/dgc check broken.json 2>&1", 1)

    if OS.mac?
      # Homebrew's sandbox keeps WebKit from drawing Mermaid, so a native engine draws here.
      system bin/"dgc", "project", "sales.json", "--engine", "chart-graphics", "--output", "sales.pdf"
      assert_equal "%PDF", (testpath/"sales.pdf").binread(4)
    else
      # No renderer runs on Linux.
      (testpath/"flow.mmd").write "flowchart LR\n  A --> B\n"
      shell_output("#{bin}/dgc render flow.mmd 2>&1", 3)
    end
  end
end
