import { FaPlus, FaHome, FaUniversity, FaMoneyBill, FaHotel, FaBriefcase, FaCog } from "react-icons/fa";

const QUICK_LINKS = [
  { icon: <FaHome />, label: "Home", question: "Hi" },
  { icon: <FaUniversity />, label: "Admission", question: "How can I apply for admission?" },
  { icon: <FaMoneyBill />, label: "Fees", question: "How can I pay my tuition fees?" },
  { icon: <FaHotel />, label: "Hostel", question: "How can I apply for hostel accommodation?" },
  { icon: <FaBriefcase />, label: "Placement", question: "How does campus placement work?" },
  { icon: <FaCog />, label: "Settings", question: "Who should I contact for general queries?" },
];

function Sidebar({ onQuickAsk }) {
  return (
    <div className="sidebar">
      <h2 className="logo">🎓 Student AI</h2>

      <button className="new-chat" onClick={() => window.location.reload()}>
        <FaPlus /> New Chat
      </button>

      <ul>
        {QUICK_LINKS.map((item) => (
          <li key={item.label} onClick={() => onQuickAsk?.(item.question)}>
            {item.icon} {item.label}
          </li>
        ))}
      </ul>
    </div>
  );
}

export default Sidebar;
