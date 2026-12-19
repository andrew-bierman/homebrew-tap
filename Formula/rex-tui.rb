class RexTui < Formula
  desc "Ratatui terminal workspace client for Rex"
  homepage "https://github.com/andrew-bierman/rex-tui"
  version "0.1.4"
  license "MIT"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/rex-tui/releases/download/rex-tui-v0.1.4/rex-tui-aarch64-apple-darwin.tar.xz"
      sha256 "8ab6868848f51ccd2b1fad1c2d38c0e6274f3fccddc703caa6573d9491a89554"
    else
      url "https://github.com/andrew-bierman/rex-tui/releases/download/rex-tui-v0.1.4/rex-tui-x86_64-apple-darwin.tar.xz"
      sha256 "fac6447a99de40134e76af38e3fa4a8cf778af2afc22484013b028fbc87c2fb3"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/rex-tui/releases/download/rex-tui-v0.1.4/rex-tui-aarch64-unknown-linux-gnu.tar.xz"
      sha256 "c061ecc9cc241e3d8a0d7ed4a5ffd48611919521e4fbcaf066daafceeafdefa9"
    else
      url "https://github.com/andrew-bierman/rex-tui/releases/download/rex-tui-v0.1.4/rex-tui-x86_64-unknown-linux-gnu.tar.xz"
      sha256 "00dfa64a2495fc60023eda2c0f1f5a878301450cc3d4dc3229849ecdc0227d48"
    end
  end

  def install
    libexec.install "rex-tui", "rex-qt-backend"
    bin.install_symlink libexec/"rex-tui"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/rex-tui --version")
    assert_predicate libexec/"rex-qt-backend", :executable?
  end
end
