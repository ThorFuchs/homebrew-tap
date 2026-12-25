class Jnc < Formula
  desc "Check, query, compare and transform JSON, with JSON Schema validation"
  homepage "https://thorfuchs.github.io/Swift-JSON/"
  # macOS: signed with a Developer ID and notarized by Apple. Linux is set below.
  url "https://github.com/ThorFuchs/Swift-JSON/releases/download/2.1.0/swift-json-2.1.0-macos-arm64.tar.gz"
  sha256 "9ed546a642a5a32282c02924b3fc1cbc51dc7aea7ba6a57067262862711fa87f"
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
      url "https://github.com/ThorFuchs/Swift-JSON/releases/download/2.1.0/swift-json-2.1.0-linux-arm64.tar.gz"
      sha256 "bbe9ee32c221252e3ee97e8faac8d7696966b6bfb685d2025d7b0136b5d5efad"
    end
    on_intel do
      url "https://github.com/ThorFuchs/Swift-JSON/releases/download/2.1.0/swift-json-2.1.0-linux-x86_64.tar.gz"
      sha256 "6664f6d088625cf7cd4b1d67935a6d08e65293ae8ece7f2b46c89e38091f6cae"
    end
  end

  def install
    # The program finds its JSON Schema files next to itself, so both stay together.
    libexec.install "bin"
    bin.install_symlink libexec/"bin/swift-json"
    bin.install_symlink libexec/"bin/swift-json" => "jnc"
    prefix.install "Licenses"

    # The released scripts complete `swift-json`. Register them for `jnc` as well.
    bash = "share/bash-completion/completions/swift-json"
    inreplace bash, "-F _swift_json swift-json", "-F _swift_json swift-json jnc"
    bash_completion.install bash
    bash_completion.install_symlink bash_completion/"swift-json" => "jnc"

    zsh = "share/zsh/site-functions/_swift-json"
    inreplace zsh, "#compdef swift-json", "#compdef swift-json jnc"
    zsh_completion.install zsh

    fish_completion.install "share/fish/vendor_completions.d/swift-json.fish"
    (buildpath/"jnc.fish").write "complete -c jnc -w swift-json\n"
    fish_completion.install "jnc.fish"
  end

  test do
    assert_match "swift-json #{version}", shell_output("#{bin}/jnc --version")
    assert_match version.to_s, shell_output("#{bin}/swift-json --version")

    (testpath/"value.json").write '{"name": "Ada"}'
    (testpath/"schema.json").write <<~JSON
      {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "required": ["name"],
        "properties": {"name": {"type": "string"}}
      }
    JSON
    assert_equal "\"Ada\"\n", shell_output("#{bin}/jnc query --compact .name value.json")
    # Validation needs the schema files next to the program.
    system bin/"jnc", "validate", "--schema", "schema.json", "value.json"
    (testpath/"invalid.json").write '{"name": 1}'
    shell_output("#{bin}/jnc validate --schema schema.json invalid.json", 1)
  end
end
