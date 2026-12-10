class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.5/abacus_0.21.5_darwin_arm64.tar.gz"
      sha256 "0bacfcdf49170e0967aab59a28b4ab8c39e796d5bc14636e7db170753d93f844"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.5/abacus_0.21.5_darwin_amd64.tar.gz"
      sha256 "2ad0f45937eacc7cee300379919bff680b8383546f0526b0ccb3e425c7d49083"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.5/abacus_0.21.5_linux_arm64.tar.gz"
      sha256 "b5a00227524e5aa5923d6c1a13574f56e61eee831abe168ba03e48e8eae0ebb7"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.5/abacus_0.21.5_linux_amd64.tar.gz"
      sha256 "78cac9053e2c093f14c1c316899be13d32b11261302b10a5aa72b22c2fc3e6a9"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
