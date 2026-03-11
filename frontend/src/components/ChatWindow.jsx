import React, { useEffect, useRef } from "react";

/*
Message format expected:

{
  role: "user" | "assistant",
  text: "message text",
  businesses: []
}

*/

function BusinessCard({ biz }) {
  return (
    <div className="business-card">

      <div className="biz-header">
        <span>{biz.name}</span>
        {biz.rating && <span>⭐ {biz.rating}</span>}
      </div>

      <div className="biz-meta">
        {biz.review_count && (
          <span>{biz.review_count} reviews</span>
        )}

        {biz.price && (
          <span>{biz.price}</span>
        )}
      </div>

      {biz.categories?.length > 0 && (
        <div className="biz-categories">
          {biz.categories.join(", ")}
        </div>
      )}

      {biz.address && (
        <div className="biz-address">
          {biz.address}
        </div>
      )}

      {biz.url && (
        <a
          href={biz.url}
          target="_blank"
          rel="noopener noreferrer"
        >
          View on Yelp →
        </a>
      )}

    </div>
  );
}

export default function ChatWindow({ messages }) {

  const bottomRef = useRef(null);

  /* Auto scroll when new message arrives */

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages]);

  if (!messages || messages.length === 0) {
    return (
      <div className="chat-window">
        <div className="bubble">
          Start a conversation to see results.
        </div>
      </div>
    );
  }

  return (
    <div className="chat-window">

      {messages.map((msg, index) => (

        <div
          key={index}
          className={`message ${msg.role}`}
        >

          <div className="bubble">

            <div className="role">
              {msg.role === "assistant"
                ? "Assistant"
                : "You"}
            </div>

            <div className="text">
              {msg.text}
            </div>

            {/* Yelp businesses */}

            {msg.businesses &&
              msg.businesses.length > 0 && (

              <div className="business-list">

                {msg.businesses.map((biz) => (

                  <BusinessCard
                    key={biz.id}
                    biz={biz}
                  />

                ))}

              </div>

            )}

          </div>

        </div>

      ))}

      {/* Scroll anchor */}

      <div ref={bottomRef} />

    </div>
  );
}