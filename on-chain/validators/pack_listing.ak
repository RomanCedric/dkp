use aiken/collection/list
use cardano/address.{VerificationKey}
use cardano/assets
use cardano/transaction.{
  NoDatum,
  Output,
  OutputReference,
  Transaction,
  placeholder,
}
use helpers.{mock_output_reference}

/// On-chain listing for a Domain Knowledge Pack (DKP).
/// Off-chain content is addressed by `content_hash` (sha256 of canonical pack).
pub type PackListing {
  pack_id: ByteArray,
  content_hash: ByteArray,
  /// Price in lovelace the buyer must pay the publisher.
  price: Int,
  /// Publisher payment credential (VKH bytes).
  publisher: ByteArray,
  /// Short license tag, e.g. "CC-BY-4.0" (UTF-8 bytes).
  license_code: ByteArray,
}

pub type Action {
  Buy
  Cancel
}

fn is_publisher_signed(tx: Transaction, publisher: ByteArray) -> Bool {
  list.has(tx.extra_signatories, publisher)
}

/// True if some output pays at least `price` lovelace to an address
/// whose payment credential is the publisher VKH.
fn pays_publisher(tx: Transaction, publisher: ByteArray, price: Int) -> Bool {
  list.any(
    tx.outputs,
    fn(out: Output) {
      when out.address.payment_credential is {
        VerificationKey(hash) ->
          hash == publisher && assets.lovelace_of(out.value) >= price
        _ -> False
      }
    },
  )
}

/// Spend validator: one listing UTxO holds PackListing datum.
/// - Buy: must pay >= price to publisher
/// - Cancel: publisher must sign
validator pack_listing {
  spend(
    datum: Option<Data>,
    redeemer: Data,
    _own_ref: OutputReference,
    tx: Transaction,
  ) {
    expect Some(raw) = datum
    expect listing: PackListing = raw
    expect action: Action = redeemer

    when action is {
      Buy ->
        listing.price >= 0 && pays_publisher(tx, listing.publisher, listing.price)

      Cancel ->
        is_publisher_signed(tx, listing.publisher)
    }
  }

  else(_) {
    fail
  }
}

// --------------------------------- TESTS --------------------------------------

fn sample_listing(publisher: ByteArray, price: Int) -> PackListing {
  PackListing {
    pack_id: #"7061636b2d31", // "pack-1" hex-ish placeholder; use real bytes in real txs
    content_hash: #"0000000000000000000000000000000000000000000000000000000000000001",
    price: price,
    publisher: publisher,
    license_code: #"43432d42592d342e30", // rough "CC-BY-4.0" bytes — replace in fixtures
  }
}

fn mock_vk_hash() -> ByteArray {
  // 28-byte-ish placeholder for tests; keep stable across tests
  #"01010101010101010101010101010101010101010101010101010101"
}

fn output_to_publisher(publisher: ByteArray, lovelace: Int) -> Output {
  // Build a minimal output; if your helpers module exposes richer mocks, use those.
  // This shape must match your installed cardano/transaction Output type.
  Output {
    address: address.from_verification_key(publisher),
    value: assets.from_lovelace(lovelace),
    datum: NoDatum,
    reference_script: None,
  }
}

// If `address.from_verification_key` / `assets.from_lovelace` are not available
// in your stdlib version, mirror the Output constructors used in giftcard helpers
// or skip these two tests until off-chain builds real fixtures.

test buy_pays_enough() {
  let publisher = mock_vk_hash()
  let listing = sample_listing(publisher, 2_000_000)
  let tx =
    Transaction {
      ..placeholder,
      outputs: [output_to_publisher(publisher, 2_000_000)],
      extra_signatories: [],
    }
  // PackListing / Action → Data for the validator ABI
  let datum: Data = listing
  let redeemer: Data = Buy

  pack_listing.spend(
    Some(datum),
    redeemer,
    mock_output_reference(0),
    tx,
  )
}

test buy_underpay() fail {
  let publisher = mock_vk_hash()
  let listing = sample_listing(publisher, 2_000_000)
  let tx =
    Transaction {
      ..placeholder,
      outputs: [output_to_publisher(publisher, 1_000_000)],
      extra_signatories: [],
    }
  let datum: Data = listing
  let redeemer: Data = Buy   // or Cancel

  pack_listing.spend(
    Some(datum),
    redeemer,
    mock_output_reference(0),
    tx,
  )
}

test cancel_with_publisher_sign() {
  let publisher = mock_vk_hash()
  let listing = sample_listing(publisher, 2_000_000)
  let tx =
    Transaction {
      ..placeholder,
      outputs: [],
      extra_signatories: [publisher],
    }
  let datum: Data = listing
  let redeemer: Data = Cancel
  pack_listing.spend(
    Some(datum),
    redeemer,
    mock_output_reference(0),
    tx,
  )
}

test cancel_without_sign() fail {
  let publisher = mock_vk_hash()
  let listing = sample_listing(publisher, 2_000_000)
  let tx =
    Transaction {
      ..placeholder,
      outputs: [],
      extra_signatories: [],
    }
  let datum: Data = listing
  let redeemer: Data = Cancel
  pack_listing.spend(
    Some(datum),
    redeemer,
    mock_output_reference(0),
    tx,
  )
}