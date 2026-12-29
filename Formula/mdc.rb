class Mdc < Formula
  desc "Build HTML, EPUB, Word, OpenDocument, Typst, LaTeX and PDF from Markdown"
  homepage "https://github.com/ThorFuchs/Swift-Markdown-Engine"
  # macOS: signed with a Developer ID and notarized by Apple. Linux is set below.
  url "https://github.com/ThorFuchs/Swift-Markdown-Engine/releases/download/1.0.0-rc.5/swift-markdown-1.0.0-rc.5-macos-arm64.tar.gz"
  sha256 "7a9c3617c8c3225c109e16d81eb13c70768110cee06e106626daf09f9c8d4bf6"
  license "Apache-2.0"

  # Candidates of 1.0 are prereleases, which the strategy for the latest release leaves out.
  livecheck do
    url :stable
    regex(/^v?(\d+(?:\.\d+)+(?:-rc\.\d+)?)$/i)
    strategy :github_releases do |json, regex|
      json.filter_map { |release| release["tag_name"]&.[](regex, 1) unless release["draft"] }
    end
  end

  on_macos do
    depends_on arch: :arm64
    depends_on macos: :sequoia
  end

  on_linux do
    on_arm do
      url "https://github.com/ThorFuchs/Swift-Markdown-Engine/releases/download/1.0.0-rc.5/swift-markdown-1.0.0-rc.5-linux-arm64.tar.gz"
      sha256 "d9579432bc8a04e6f7d3da2afe76484c10720097cf2f85cfabd0711f90d17341"
    end
    on_intel do
      url "https://github.com/ThorFuchs/Swift-Markdown-Engine/releases/download/1.0.0-rc.5/swift-markdown-1.0.0-rc.5-linux-x86_64.tar.gz"
      # Homebrew would read 86.64 out of this name.
      version "1.0.0-rc.5"
      sha256 "b542d2656fd2cd717fe35a94dd3db660bd8419ad0ecacdcd9f0662201263c9e8"
    end
  end

  def install
    # The program finds its fonts and data next to itself, so they stay together.
    libexec.install "bin"
    bin.install_symlink libexec/"bin/mdc"
    bin.install_symlink libexec/"bin/mdc" => "swift-markdown"
    prefix.install "Licenses"

    # Every script completes both names; bash and fish look it up by the name of the file.
    generate_completions_from_executable(bin/"mdc", "completions")
    bash_completion.install_symlink bash_completion/"mdc" => "swift-markdown"
    fish_completion.install_symlink fish_completion/"mdc.fish" => "swift-markdown.fish"
  end

  test do
    assert_match "swift-markdown #{version}", shell_output("#{bin}/mdc --version")
    assert_match version.to_s, shell_output("#{bin}/swift-markdown --version")

    (testpath/"report.md").write "# Falling\n\n$$s = \\frac{1}{2} g t^2$$\n"
    # The PDF needs the fonts next to the program.
    system bin/"mdc", "build", "report.md", "--output", "out", "--target", "html,docx,pdf", "--strict"
    assert_match "<mfrac>", (testpath/"out/index.html").read
    assert_equal "%PDF-", (testpath/"out/document.pdf").binread(5)
    (testpath/"draft.md").write "$\\frac{a}{b$\n"
    shell_output("#{bin}/mdc check draft.md 2>&1", 1)
  end
end
